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


# --------------------------------------------------------------------------
# Scene nuove, piu' ricche di dettagli
# --------------------------------------------------------------------------
def _mattoni(d, x0, y0, x1, y1, base, rng):
    for row, y in enumerate(range(y0, y1, 56)):
        off = 0 if row % 2 else -60
        for x in range(x0 + off, x1, 120):
            v = rng.randint(-14, 14)
            col = tuple(max(0, min(255, c + v)) for c in base)
            d.rounded_rectangle([x + 4, y + 4, x + 116, y + 52], 8, fill=col)


def _lucine(d, y, rng, ampiezza=60, n=14):
    pts = [(x, y + ampiezza * math.sin(x / W * math.pi)) for x in range(0, W + 1, 20)]
    d.line(pts, fill=INK, width=5)
    for i in range(n):
        x = 40 + i * (W - 80) / (n - 1)
        yy = y + ampiezza * math.sin(x / W * math.pi)
        col = rng.choice([(255, 90, 90), (255, 220, 80), (110, 220, 120), (100, 170, 255), (255, 140, 220)])
        d.ellipse([x - 16, yy + 4, x + 16, yy + 40], fill=col, outline=INK, width=4)


def _pavimento_legno(d, col, rng):
    d.rectangle([0, GROUND, W, H], fill=col)
    for y in range(GROUND + 40, H, 70):
        d.line([0, y, W, y], fill=tuple(c - 25 for c in col), width=4)
        for x in range(rng.randint(0, 200), W, 260):
            d.line([x, y - 70, x, y], fill=tuple(c - 25 for c in col), width=4)
    d.rectangle([0, GROUND - 10, W, GROUND + 30], fill=tuple(min(255, c + 25) for c in col), outline=INK, width=8)


def cabaret(rng):
    bg = Image.new("RGB", (W, H), (120, 50, 45))
    d = ImageDraw.Draw(bg)
    _mattoni(d, 0, 0, W, GROUND, (150, 64, 54), rng)
    # insegna al neon
    for glow, w in (((255, 120, 200), 26), ((255, 230, 250), 8)):
        d.rounded_rectangle([170, 330, 910, 560], 40, outline=glow, width=w)
    d.text((W // 2, 445), "RIDI!", fill=(255, 240, 120), font_size=170, anchor="mm", stroke_width=6, stroke_fill=(255, 120, 60))
    # faretti dall'alto
    luce = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(luce)
    ld.polygon([(470, 0), (610, 0), (900, GROUND), (180, GROUND)], fill=(255, 240, 200, 70))
    bg.paste(Image.alpha_composite(bg.convert("RGBA"), luce).convert("RGB"))
    d = ImageDraw.Draw(bg)
    # sgabello e tavolini con candele
    for x in (110, 970):
        d.ellipse([x - 70, 1330, x + 70, 1370], fill=(60, 40, 40), outline=INK, width=6)
        d.line([x, 1370, x, 1545], fill=INK, width=12)
        d.rounded_rectangle([x - 14, 1270, x + 14, 1332], 6, fill=(255, 245, 220), outline=INK, width=5)
        d.ellipse([x - 9, 1245, x + 9, 1272], fill=(255, 200, 60))
    _pavimento_legno(d, (110, 70, 45), rng)
    return bg


def studio_tv(rng):
    bg = _grad((40, 30, 90), (110, 60, 160))
    d = ImageDraw.Draw(bg)
    # pannelli luminosi a scacchiera
    for x in range(0, W, 135):
        for y in range(280, 1100, 135):
            if (x // 135 + y // 135) % 2 == 0:
                d.rounded_rectangle([x + 8, y + 8, x + 127, y + 127], 16, fill=(80, 60, 170))
    # punti interrogativi luminosi
    for x, y, s in ((140, 420, 150), (900, 360, 120), (820, 900, 170), (230, 980, 110)):
        d.text((x, y), "?", fill=(255, 210, 80), font_size=s, anchor="mm", stroke_width=6, stroke_fill=(255, 120, 60))
    # file di lampadine come nei quiz televisivi
    for x in range(30, W, 60):
        for y in (1180, 1235):
            d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=rng.choice([(255, 230, 120), (255, 255, 220)]), outline=INK, width=3)
    # podio
    d.polygon([(700, 1260), (1040, 1260), (1010, GROUND), (730, GROUND)], fill=(230, 70, 90), outline=INK)
    d.rectangle([700, 1240, 1040, 1270], fill=(255, 200, 80), outline=INK, width=6)
    d.ellipse([835, 1180, 905, 1245], fill=(255, 60, 60), outline=INK, width=6)  # pulsante
    d.rectangle([0, GROUND, W, H], fill=(50, 40, 90))
    for x in range(0, W, 90):
        d.polygon([(x, GROUND + 30), (x + 45, GROUND + 30), (x - 60, H), (x - 105, H)], fill=(65, 55, 115))
    d.rectangle([0, GROUND - 10, W, GROUND + 30], fill=(255, 200, 80), outline=INK, width=8)
    return bg


def salotto(rng):
    parete = rng.choice([(255, 214, 180), (200, 230, 215), (215, 210, 245)])
    bg = Image.new("RGB", (W, H), parete)
    d = ImageDraw.Draw(bg)
    for x in range(0, W, 70):  # carta da parati a righe
        d.rectangle([x, 0, x + 30, 1250], fill=tuple(min(255, c + 12) for c in parete))
    d.rectangle([0, 1250, W, GROUND], fill=tuple(c - 30 for c in parete))
    d.line([0, 1250, W, 1250], fill=INK, width=8)
    # quadri
    for x0, y0, w, h, col in ((110, 330, 260, 200, (140, 205, 250)), (440, 300, 200, 260, (255, 190, 120)), (720, 360, 250, 170, (170, 225, 150))):
        d.rectangle([x0, y0, x0 + w, y0 + h], fill=(250, 245, 235), outline=(150, 100, 60), width=16)
        d.rectangle([x0 + 30, y0 + 30, x0 + w - 30, y0 + h - 30], fill=col)
        d.ellipse([x0 + w // 2 - 25, y0 + 45, x0 + w // 2 + 25, y0 + 95], fill=(255, 235, 120))
    # lampada e pianta
    d.line([960, 900, 960, 1545], fill=INK, width=10)
    d.polygon([(890, 900), (1030, 900), (1000, 790), (920, 790)], fill=(255, 220, 120), outline=INK)
    d.rounded_rectangle([40, 1380, 170, 1545], 16, fill=(214, 112, 70), outline=INK, width=7)
    for a in range(-60, 61, 30):
        x2 = 105 + 140 * math.sin(math.radians(a)); y2 = 1380 - 220 * math.cos(math.radians(a))
        d.ellipse([x2 - 30, y2 - 55, x2 + 30, y2 + 55], fill=(70, 170, 90), outline=INK, width=5)
    # divano sullo sfondo
    d.rounded_rectangle([220, 1110, 860, 1300], 50, fill=(230, 90, 90), outline=INK, width=8)
    d.rounded_rectangle([190, 1220, 890, 1400], 40, fill=(245, 110, 105), outline=INK, width=8)
    for x in (330, 540):
        d.rounded_rectangle([x, 1160, x + 190, 1250], 30, fill=(255, 220, 120), outline=INK, width=6)
    _pavimento_legno(d, (190, 130, 80), rng)
    return bg


def biblioteca(rng):
    bg = Image.new("RGB", (W, H), (120, 80, 55))
    d = ImageDraw.Draw(bg)
    for y in range(260, GROUND, 230):  # scaffali pieni di libri
        d.rectangle([0, y + 190, W, y + 218], fill=(90, 55, 35), outline=INK, width=6)
        x = 10
        while x < W - 30:
            w, h = rng.randint(28, 52), rng.randint(120, 185)
            col = rng.choice([(220, 70, 70), (70, 120, 220), (240, 190, 70), (90, 180, 110), (170, 100, 200), (240, 240, 230)])
            if rng.random() < 0.08:
                d.polygon([(x, y + 190), (x + 30, y + 190 - h), (x + 30 + w, y + 190 - h + 10), (x + w, y + 190)], fill=col, outline=INK)
                x += w + 40
                continue
            d.rectangle([x, y + 190 - h, x + w, y + 190], fill=col, outline=INK, width=4)
            d.line([x + 6, y + 210 - h, x + w - 6, y + 210 - h], fill=(255, 230, 150), width=4)
            x += w + 3
    # finestra tonda con luce
    d.ellipse([380, 300, 700, 620], fill=(180, 220, 255), outline=(90, 55, 35), width=22)
    d.line([540, 300, 540, 620], fill=(90, 55, 35), width=12); d.line([380, 460, 700, 460], fill=(90, 55, 35), width=12)
    _pavimento_legno(d, (150, 95, 60), rng)
    return bg


def piazza(rng):
    bg = _grad((120, 190, 255), (255, 225, 190))
    d = ImageDraw.Draw(bg)
    _cloud(d, 80, 330, 0.9); _cloud(d, 720, 260, 0.7)
    cols = [(240, 170, 110), (250, 210, 140), (230, 140, 110), (245, 195, 160)]
    x = -30
    while x < W:  # palazzi italiani con persiane e balconi
        w, h = rng.randint(220, 300), rng.randint(650, 900)
        col = rng.choice(cols)
        d.rectangle([x, GROUND - h, x + w, GROUND], fill=col, outline=INK, width=7)
        d.rectangle([x - 10, GROUND - h - 24, x + w + 10, GROUND - h], fill=(190, 90, 60), outline=INK, width=6)
        for wy in range(GROUND - h + 60, GROUND - 200, 170):
            for wx in range(x + 35, x + w - 60, 95):
                d.rectangle([wx, wy, wx + 55, wy + 95], fill=(255, 245, 220), outline=INK, width=4)
                d.rectangle([wx - 18, wy, wx, wy + 95], fill=(70, 140, 90), outline=INK, width=3)
                d.rectangle([wx + 55, wy, wx + 73, wy + 95], fill=(70, 140, 90), outline=INK, width=3)
                if rng.random() < 0.4:
                    d.ellipse([wx + 5, wy + 82, wx + 50, wy + 112], fill=(240, 90, 110), outline=INK, width=3)
        x += w
    # fontana
    d.ellipse([340, 1440, 740, 1530], fill=(150, 200, 240), outline=INK, width=8)
    d.rectangle([520, 1260, 560, 1470], fill=(220, 215, 205), outline=INK, width=6)
    for k in range(-2, 3):
        d.arc([540 + k * 40 - 90, 1230, 540 + k * 40 + 90, 1450], 200, 340, fill=(120, 190, 255), width=8)
    d.rectangle([0, GROUND, W, H], fill=(200, 180, 160))
    for y in range(GROUND + 40, H, 60):
        for x in range((y // 60 % 2) * 45, W, 90):
            d.rounded_rectangle([x + 4, y + 4, x + 86, y + 56], 10, fill=(215, 195, 175))
    d.rectangle([0, GROUND - 10, W, GROUND + 30], fill=(225, 205, 185), outline=INK, width=8)
    return bg


def inverno(rng):
    bg = _grad((60, 80, 150), (170, 190, 235))
    d = ImageDraw.Draw(bg)
    d.ellipse([780, 250, 920, 390], fill=(250, 250, 225))
    # casette con tetti innevati
    for x0, w, h, col in ((-40, 330, 420, (200, 90, 70)), (330, 300, 360, (90, 140, 200)), (680, 380, 460, (230, 180, 90))):
        d.rectangle([x0, 1450 - h, x0 + w, 1450], fill=col, outline=INK, width=7)
        d.polygon([(x0 - 30, 1450 - h), (x0 + w // 2, 1450 - h - 190), (x0 + w + 30, 1450 - h)], fill=(250, 250, 255), outline=INK)
        for wx in range(x0 + 50, x0 + w - 60, 110):
            d.rectangle([wx, 1450 - h + 90, wx + 60, 1450 - h + 170], fill=(255, 220, 120), outline=INK, width=5)
    _lucine(d, 820, rng, 50)
    # albero di Natale
    for k, (w, y) in enumerate(((300, 1250), (240, 1130), (170, 1010))):
        d.polygon([(150 - w // 2, y + 150), (150, y - 40), (150 + w // 2, y + 150)], fill=(40, 140, 80), outline=INK)
    d.polygon([(150, 935), (162, 965), (195, 965), (168, 985), (178, 1018), (150, 998), (122, 1018), (132, 985), (105, 965), (138, 965)], fill=(255, 220, 80), outline=INK)
    d.rectangle([0, GROUND, W, H], fill=(240, 245, 255))
    d.rectangle([0, GROUND - 10, W, GROUND + 30], fill=(255, 255, 255), outline=INK, width=8)
    for _ in range(140):  # neve
        x, y, r = rng.randint(0, W), rng.randint(0, GROUND), rng.choice([3, 4, 5, 6])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
    return bg


def caffetteria(rng):
    bg = Image.new("RGB", (W, H), (245, 225, 195))
    d = ImageDraw.Draw(bg)
    for x in range(0, W, 60):
        d.rectangle([x, 1100, x + 30, GROUND], fill=(120, 75, 50))
    d.rectangle([0, 1100, W, GROUND], outline=INK, width=6)
    # lavagna del menu
    from PIL import ImageFont
    import os
    fnt = ImageFont.truetype(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/fonts/Inter-Bold.otf"), 50)
    d.rounded_rectangle([70, 290, 660, 760], 20, fill=(45, 50, 50), outline=(150, 100, 60), width=18)
    for i, r in enumerate(("CAFFÈ", "CAPPUCCINO", "CORNETTO", "SORRISO: GRATIS")):
        d.text((115, 335 + i * 100), r, fill=(255, 250, 230), font=fnt)
    # mensola con tazze e barattoli
    d.rectangle([700, 520, 1040, 545], fill=(150, 100, 60), outline=INK, width=6)
    for k, x in enumerate(range(720, 1030, 80)):
        col = rng.choice([(255, 255, 255), (240, 120, 110), (120, 190, 240), (255, 220, 120)])
        d.rounded_rectangle([x, 440, x + 60, 520], 10, fill=col, outline=INK, width=5)
    # lampade a sospensione
    for x in (300, 780):
        d.line([x, 0, x, 160], fill=INK, width=6)
        d.pieslice([x - 90, 110, x + 90, 290], 180, 360, fill=(40, 120, 110), outline=INK, width=6)
        d.ellipse([x - 25, 180, x + 25, 225], fill=(255, 235, 150))
    _lucine(d, 820, rng, 30, 12)
    _pavimento_legno(d, (170, 120, 80), rng)
    return bg


def _finitura(img):
    """Vignettatura morbida: da' profondita' e stacca i personaggi dallo sfondo."""
    import numpy as np
    a = np.asarray(img).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.55) / (H * 0.7)) ** 2)
    k = np.clip(1 - 0.35 * np.clip(r - 0.55, 0, 1), 0.6, 1)[..., None]
    return Image.fromarray(np.clip(a * k, 0, 255).astype("uint8"))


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
    "cabaret": (cabaret, "locale di cabaret con muro di mattoni e insegna al neon: comicita', spettacolo"),
    "studio_tv": (studio_tv, "studio televisivo dei quiz con luci e podio: giochi, quiz, televisione"),
    "salotto": (salotto, "salotto di casa con divano e quadri: famiglia, relax, abitudini, casa"),
    "biblioteca": (biblioteca, "biblioteca piena di libri: libri, cultura, storia, lettura, studio"),
    "piazza": (piazza, "piazza italiana con palazzi colorati e fontana: Italia, citta', turismo, tradizioni"),
    "inverno": (inverno, "paesino innevato con albero di Natale e lucine: Natale, feste, inverno, neve"),
    "caffetteria": (caffetteria, "bar caffetteria con menu e tazze: caffe', colazione, cibo, chiacchiere"),
}

# scene tra cui ruotano gli altri formati (una diversa ogni giorno)
SCENE_FORMATO = {
    "freddura": ["cabaret", "palco", "salotto", "caffetteria", "piazza", "inverno", "cucina", "bosco"],
    "quiz": ["studio_tv", "scuola", "biblioteca", "laboratorio", "piazza", "spazio", "salotto", "montagna"],
}


def scena_del_giorno(formato, giorno):
    lista = SCENE_FORMATO[formato]
    return lista[giorno.toordinal() % len(lista)]


def disegna(nome, seed="x"):
    fn = SCENE.get(nome, SCENE["cucina"])[0]
    return _finitura(fn(random.Random(seed)))


if __name__ == "__main__":
    import sys
    tiles = [disegna(n).resize((270, 480)) for n in SCENE]
    sheet = Image.new("RGB", (270 * 6, 480 * 3), (255, 255, 255))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 6) * 270, (i // 6) * 480))
    sheet.save(sys.argv[1] if len(sys.argv) > 1 else "scene.png")
