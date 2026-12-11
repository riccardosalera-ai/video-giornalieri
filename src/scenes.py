"""Ambientazioni disegnate dal codice. I personaggi poggiano sul suolo a y=1580.

Ogni funzione restituisce uno sfondo 1080x1920. L'agente sceglie la scena piu'
adatta all'argomento tra quelle in SCENE.
"""
import math, random
from PIL import Image, ImageDraw

W, H = 1080, 1920
INK = (8, 6, 12)
GROUND = 1550


def _grad(top, bottom, h=H):
    img = Image.new("RGB", (W, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / (h - 1)
        d.line([0, y, W, y], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return img


def _cloud(d, x, y, s=1.0):
    for dx, dy, r in ((0, 0, 55), (60, -25, 65), (125, 0, 55), (60, 15, 60)):
        d.ellipse([x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s], fill=(255, 255, 255))


def _ground(d, color, edge):
    d.rectangle([0, GROUND, W, H], fill=color)
    d.rectangle([0, GROUND - 10, W, GROUND + 30], fill=edge, outline=INK, width=8)


def cucina(rng):
    bg = Image.new("RGB", (W, H), (255, 226, 170))
    d = ImageDraw.Draw(bg)
    for y in range(0, 1450, 90):
        for x in range((y // 90 % 2) * 45 - 45, W, 90):
            d.rounded_rectangle([x + 4, y + 4, x + 86, y + 86], 10, fill=(255, 236, 196))
    d.rounded_rectangle([600, 330, 1010, 700], 26, fill=(140, 205, 250), outline=INK, width=10)
    d.ellipse([860, 380, 960, 480], fill=(255, 220, 90))
    d.line([805, 330, 805, 700], fill=INK, width=10)
    d.line([600, 515, 1010, 515], fill=INK, width=10)
    d.rectangle([70, 610, 480, 640], fill=(160, 95, 55), outline=INK, width=8)
    for x in (110, 230, 350):
        d.rounded_rectangle([x, 540, x + 80, 612], 16, fill=(255, 255, 255), outline=INK, width=7)
    _ground(d, (170, 105, 62), (196, 128, 80))
    return bg


def spazio(rng):
    bg = _grad((20, 16, 60), (70, 40, 120))
    d = ImageDraw.Draw(bg)
    for _ in range(160):
        x, y, r = rng.randint(0, W), rng.randint(0, GROUND), rng.choice([2, 2, 3, 4])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 230))
    d.ellipse([650, 320, 950, 620], fill=(255, 170, 90), outline=INK, width=10)
    d.ellipse([600, 440, 1000, 500], outline=INK, width=10)
    d.ellipse([720, 380, 780, 430], fill=(235, 140, 70))
    d.ellipse([80, 700, 200, 820], fill=(140, 220, 255), outline=INK, width=8)
    # razzo
    d.polygon([(260, 380), (300, 300), (340, 380)], fill=(240, 80, 80), outline=INK)
    d.rounded_rectangle([260, 375, 340, 520], 20, fill=(240, 240, 250), outline=INK, width=8)
    d.ellipse([282, 410, 318, 446], fill=(140, 220, 255), outline=INK, width=6)
    d.polygon([(275, 520), (300, 590), (325, 520)], fill=(255, 200, 60))
    d.rectangle([0, GROUND, W, H], fill=(180, 180, 200))
    d.rectangle([0, GROUND - 10, W, GROUND + 30], fill=(210, 210, 225), outline=INK, width=8)
    for x in range(40, W, 170):
        d.ellipse([x, GROUND + 90, x + 110, GROUND + 140], fill=(150, 150, 175), outline=INK, width=5)
    return bg


def spiaggia(rng):
    bg = _grad((120, 200, 255), (200, 240, 255), 1200).resize((W, 1200))
    full = Image.new("RGB", (W, H), (250, 220, 150))
    full.paste(bg, (0, 0))
    d = ImageDraw.Draw(full)
    d.ellipse([760, 260, 940, 440], fill=(255, 220, 80), outline=INK, width=8)
    _cloud(d, 120, 380); _cloud(d, 520, 560, 0.7)
    d.rectangle([0, 1050, W, 1250], fill=(40, 150, 210))
    for x in range(0, W, 120):
        d.arc([x, 1020, x + 120, 1080], 0, 180, fill=(255, 255, 255), width=8)
    d.rectangle([0, 1250, W, H], fill=(250, 220, 150))
    # ombrellone
    d.line([170, 900, 170, 1540], fill=INK, width=14)
    d.pieslice([-30, 780, 370, 1020], 180, 360, fill=(240, 80, 90), outline=INK, width=10)
    d.pieslice([90, 780, 250, 1020], 180, 360, fill=(255, 255, 255), outline=INK, width=6)
    d.rectangle([0, GROUND - 10, W, GROUND + 30], fill=(240, 205, 130), outline=INK, width=8)
    return full


def montagna(rng):
    bg = _grad((140, 200, 255), (220, 240, 255))
    d = ImageDraw.Draw(bg)
    _cloud(d, 100, 360); _cloud(d, 700, 300, 0.8)
    for x0, peak, col in ((-200, 620, (120, 140, 170)), (300, 480, (100, 120, 155)), (650, 700, (130, 150, 180))):
        d.polygon([(x0, 1500), (x0 + 400, peak), (x0 + 800, 1500)], fill=col, outline=INK)
        d.polygon([(x0 + 400, peak), (x0 + 330, peak + 120), (x0 + 370, peak + 100), (x0 + 400, peak + 140),
                   (x0 + 440, peak + 100), (x0 + 470, peak + 120)], fill=(255, 255, 255))
    for x in (60, 900, 980):
        d.polygon([(x, 1460), (x + 60, 1240), (x + 120, 1460)], fill=(40, 130, 80), outline=INK)
    _ground(d, (110, 180, 90), (130, 200, 100))
    return bg


def citta(rng):
    bg = _grad((255, 190, 140), (255, 230, 190))
    d = ImageDraw.Draw(bg)
    d.ellipse([430, 330, 650, 550], fill=(255, 230, 120))
    x = -20
    while x < W:
        w, h = rng.randint(120, 200), rng.randint(500, 1000)
        col = rng.choice([(110, 120, 170), (140, 110, 160), (90, 140, 170), (160, 130, 140)])
        d.rectangle([x, GROUND - h, x + w, GROUND], fill=col, outline=INK, width=8)
        for wy in range(GROUND - h + 40, GROUND - 60, 90):
            for wx in range(x + 22, x + w - 40, 55):
                d.rectangle([wx, wy, wx + 30, wy + 45], fill=(255, 235, 150) if rng.random() < 0.6 else (70, 80, 120))
        x += w + rng.randint(5, 25)
    _ground(d, (90, 90, 100), (150, 150, 160))
    for xs in range(0, W, 160):
        d.rectangle([xs + 20, GROUND + 160, xs + 110, GROUND + 180], fill=(240, 240, 240))
    return bg


def scuola(rng):
    bg = Image.new("RGB", (W, H), (190, 225, 200))
    d = ImageDraw.Draw(bg)
    d.rectangle([0, 1100, W, GROUND], fill=(150, 195, 165))
    d.rounded_rectangle([90, 320, 990, 860], 20, fill=(40, 90, 70), outline=(140, 90, 50), width=24)
    d.text((170, 420), "2 + 2 = 4", fill=(255, 255, 255), font_size=110)
    d.text((170, 600), "A B C", fill=(255, 255, 200), font_size=110)
    d.ellipse([760, 560, 900, 700], outline=(255, 255, 255), width=8)
    d.ellipse([860, 930, 1000, 1070], fill=(255, 255, 255), outline=INK, width=8)
    d.line([930, 1000, 930, 950], fill=INK, width=6); d.line([930, 1000, 965, 1000], fill=INK, width=6)
    _ground(d, (190, 140, 90), (210, 160, 105))
    return bg


def laboratorio(rng):
    bg = Image.new("RGB", (W, H), (220, 235, 250))
    d = ImageDraw.Draw(bg)
    d.rectangle([0, 900, W, GROUND], fill=(200, 220, 240))
    d.rectangle([60, 640, 1020, 670], fill=(150, 160, 180), outline=INK, width=8)
    for x, col in ((120, (120, 230, 140)), (300, (255, 120, 170)), (480, (120, 200, 255)), (700, (255, 210, 80))):
        d.rectangle([x + 30, 470, x + 70, 540], fill=(240, 250, 255), outline=INK, width=6)
        d.polygon([(x + 30, 540), (x, 640), (x + 100, 640), (x + 70, 540)], fill=col, outline=INK)
        for k in range(3):
            d.ellipse([x + 40 + k * 10, 430 - k * 40, x + 60 + k * 10, 450 - k * 40], outline=col, width=5)
    # atomo
    cx, cy = 820, 1080
    for a in (0, 60, 120):
        pts = [(cx + 150 * math.cos(t) * math.cos(math.radians(a)) - 50 * math.sin(t) * math.sin(math.radians(a)),
                cy + 150 * math.cos(t) * math.sin(math.radians(a)) + 50 * math.sin(t) * math.cos(math.radians(a)))
               for t in [i * math.pi / 30 for i in range(61)]]
        d.line(pts, fill=(90, 120, 200), width=6)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(255, 120, 120), outline=INK, width=5)
    _ground(d, (170, 180, 200), (200, 210, 225))
    return bg


def sport(rng):
    bg = _grad((90, 170, 255), (180, 220, 255))
    d = ImageDraw.Draw(bg)
    d.rectangle([0, 700, W, 1150], fill=(80, 80, 120))
    for row in range(5):
        for x in range(0, W, 46):
            col = rng.choice([(240, 80, 80), (255, 210, 70), (80, 160, 240), (250, 250, 250), (120, 220, 120)])
            d.ellipse([x + 6, 720 + row * 85, x + 40, 754 + row * 85], fill=col)
    for x in (100, 980):
        d.line([x, 300, x, 700], fill=INK, width=12)
        d.rectangle([x - 60, 260, x + 60, 320], fill=(255, 255, 220), outline=INK, width=8)
    d.rectangle([0, 1150, W, H], fill=(70, 170, 80))
    for y in range(1150, H, 120):
        d.rectangle([0, y, W, y + 60], fill=(80, 185, 90))
    d.ellipse([440, 1250, 640, 1350], outline=(255, 255, 255), width=8)
    d.rectangle([0, GROUND - 10, W, GROUND + 30], fill=(255, 255, 255), outline=INK, width=6)
    return bg


def bosco(rng):
    bg = _grad((170, 225, 255), (220, 245, 230))
    d = ImageDraw.Draw(bg)
    d.ellipse([780, 260, 940, 420], fill=(255, 225, 100))
    for x in range(-60, W + 60, 150):
        h = rng.randint(650, 900)
        d.rectangle([x + 55, GROUND - h * 0.45, x + 95, GROUND], fill=(130, 85, 50), outline=INK, width=6)
        d.ellipse([x - 30, GROUND - h, x + 180, GROUND - h * 0.35], fill=rng.choice([(60, 160, 90), (80, 180, 100), (50, 140, 80)]), outline=INK, width=7)
    for _ in range(14):
        x, y = rng.randint(0, W), rng.randint(GROUND + 60, H - 40)
        d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=rng.choice([(255, 120, 160), (255, 230, 90), (255, 255, 255)]))
    _ground(d, (100, 175, 85), (120, 195, 95))
    return bg


def palco(rng):
    bg = Image.new("RGB", (W, H), (60, 30, 70))
    d = ImageDraw.Draw(bg)
    for x0, sgn in ((0, 1), (W, -1)):
        for k in range(5):
            x = x0 + sgn * k * 50
            d.rectangle([min(x, x + sgn * 60), 0, max(x, x + sgn * 60), GROUND], fill=(200, 40, 60) if k % 2 == 0 else (170, 30, 50))
    d.rectangle([0, 0, W, 140], fill=(200, 40, 60))
    for x in range(0, W, 90):
        d.ellipse([x, 100, x + 90, 180], fill=(200, 40, 60))
    for cx in (300, 780):  # coni di luce
        d.polygon([(cx - 40, 180), (cx + 40, 180), (cx + 260, GROUND), (cx - 260, GROUND)], fill=(110, 80, 110))
    for x in range(120, W - 100, 140):
        d.polygon([(x, 900), (x + 12, 935), (x + 50, 935), (x + 20, 958), (x + 32, 995), (x, 972), (x - 32, 995), (x - 20, 958), (x - 50, 935), (x - 12, 935)], fill=(255, 220, 90))
    _ground(d, (120, 70, 40), (160, 100, 60))
    return bg


SCENE = {
    "cucina": (cucina, "cucina di casa: cibo, cucina, famiglia, casa, economia quotidiana"),
    "spazio": (spazio, "spazio e cielo stellato: astronomia, razzi, pianeti, satelliti"),
    "spiaggia": (spiaggia, "spiaggia al mare: vacanze, estate, mare, animali marini, turismo"),
    "montagna": (montagna, "montagne innevate: montagna, neve, sci, clima, natura alpina, inverno"),
    "citta": (citta, "citta' al tramonto: tecnologia, lavoro, economia, trasporti, aziende, urbanistica"),
    "scuola": (scuola, "aula scolastica con lavagna: scuola, istruzione, libri, cultura, lingue"),
    "laboratorio": (laboratorio, "laboratorio scientifico: scienza, medicina, scoperte, chimica, ricerca"),
    "sport": (sport, "stadio con pubblico: sport, gare, record, olimpiadi"),
    "bosco": (bosco, "bosco con fiori: animali, ambiente, piante, ecologia, natura"),
    "palco": (palco, "palco con sipario e luci: musica, cinema, spettacolo, premi, arte, feste"),
}


def disegna(nome, seed="x"):
    fn = SCENE.get(nome, SCENE["cucina"])[0]
    return fn(random.Random(seed))


if __name__ == "__main__":
    import sys
    tiles = [disegna(n).resize((270, 480)) for n in SCENE]
    sheet = Image.new("RGB", (270 * 5, 480 * 2), (255, 255, 255))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 5) * 270, (i // 5) * 480))
    sheet.save(sys.argv[1] if len(sys.argv) > 1 else "scene.png")
