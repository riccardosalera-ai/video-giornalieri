"""Bozze di personaggi alternativi (stesso stile marionetta: corpo + occhi + bocca)."""
import math
from PIL import Image, ImageDraw
from puppets import _canvas, _down, _ell, _poly, _rrect, _s, SS, OUT, LW, eyes, mouth

CW, CH = 520, 760


def _cheeks(d, pts, r, col=(255, 120, 140, 150)):
    for cx, cy in pts:
        d.ellipse(_s([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6]), fill=col)


def _face(img, eye_c, r, mouth_c, mw, sleepy=False, look=(0, 0), smile=0.8, open_=0.5):
    img.alpha_composite(eyes(CW, CH, eye_c, r, look=look, brow="happy"))
    if sleepy:  # palpebre a meta': aria da pigrone
        lid = _canvas(CW, CH)
        d = ImageDraw.Draw(lid)
        for cx, cy in eye_c:
            d.chord(_s([cx - r - 3, cy - r * 1.2, cx + r + 3, cy + r * 0.9]), 180, 360, fill=SLEEPY_LID, outline=OUT, width=7 * SS)
        img.alpha_composite(_down(lid))
    img.alpha_composite(mouth(CW, CH, mouth_c[0], mouth_c[1], mw, open_, smile=smile))
    return img


SLEEPY_LID = (0, 0, 0, 0)


# ------------------------------------------------------------ A: orso + pinguina
def bruno_orso():
    global SLEEPY_LID
    img = _canvas(CW, CH); d = ImageDraw.Draw(img)
    fur, fur_l = (170, 115, 70, 255), (225, 185, 140, 255)
    for x in (95, 425):
        _ell(d, [x - 70, 90, x + 70, 230], fur); d.ellipse(_s([x - 38, 125, x + 38, 200]), fill=fur_l)
    _ell(d, [40, 380, 480, 760], fur)                        # pancia
    d.ellipse(_s([130, 470, 390, 740]), fill=fur_l)
    _ell(d, [60, 110, 460, 470], fur)                        # testa
    _ell(d, [175, 300, 345, 430], fur_l)                     # muso
    d.ellipse(_s([232, 305, 288, 345]), fill=OUT)            # naso
    _ell(d, [10, 520, 110, 640], fur); _ell(d, [410, 520, 510, 640], fur)  # zampe
    _cheeks(d, [(130, 330), (390, 330)], 34)
    # cuffia da notte
    _poly(d, [(110, 160), (410, 160), (470, 40), (300, 70)], (90, 140, 230, 255))
    _ell(d, [440, 15, 500, 75], (255, 255, 255, 255))
    out = _down(img)
    SLEEPY_LID = (170, 115, 70, 255)
    return _face(out, [(195, 250), (325, 250)], 42, (260, 395), 80, sleepy=True)


def pina_pinguina():
    img = _canvas(CW, CH); d = ImageDraw.Draw(img)
    blk, wht, ora = (45, 55, 80, 255), (250, 250, 255, 255), (255, 160, 50, 255)
    _ell(d, [150, 690, 250, 750], ora); _ell(d, [270, 690, 370, 750], ora)       # piedi
    _ell(d, [70, 140, 450, 730], blk)                                             # corpo
    d.ellipse(_s([130, 300, 390, 715]), fill=wht)
    d.ellipse(_s([140, 190, 380, 420]), fill=wht)
    _ell(d, [25, 380, 115, 600], blk); _ell(d, [405, 330, 495, 550], blk)        # ali (una alzata)
    _poly(d, [(225, 355), (295, 355), (260, 395)], ora)                           # becco
    _cheeks(d, [(165, 365), (355, 365)], 30)
    # fiocco
    _poly(d, [(330, 150), (400, 110), (400, 190)], (255, 90, 150, 255))
    _poly(d, [(330, 150), (260, 110), (260, 190)], (255, 90, 150, 255))
    _ell(d, [312, 132, 348, 168], (255, 140, 180, 255))
    out = _down(img)
    return _face(out, [(205, 290), (315, 290)], 46, (260, 440), 70)


# ------------------------------------------------------------ B: bradipo + scoiattola
def otto_bradipo():
    global SLEEPY_LID
    img = _canvas(CW, CH); d = ImageDraw.Draw(img)
    fur, mask, light = (150, 130, 110, 255), (95, 75, 60, 255), (230, 215, 190, 255)
    _ell(d, [60, 360, 460, 760], fur)                         # corpo
    d.ellipse(_s([140, 440, 380, 730]), fill=light)
    _rrect(d, [0, 420, 120, 520], 50, fur); _rrect(d, [400, 420, 520, 520], 50, fur)   # braccia
    for x in (10, 470):
        for k in range(3):
            d.line(_s([x + k * 14, 515, x + k * 14 - 6, 545]), fill=OUT, width=6 * SS)
    _ell(d, [50, 80, 470, 470], fur)                          # testa
    _ell(d, [95, 160, 425, 430], light)                       # faccia chiara
    for cx in (185, 335):                                     # macchie scure attorno agli occhi
        d.ellipse(_s([cx - 75, 225, cx + 75, 315]), fill=mask)
    d.ellipse(_s([235, 320, 285, 355]), fill=OUT)             # naso
    _cheeks(d, [(140, 360), (380, 360)], 30)
    # foglia in testa
    _poly(d, [(260, 95), (330, 20), (360, 60), (300, 110)], (90, 190, 90, 255))
    out = _down(img)
    SLEEPY_LID = (95, 75, 60, 255)
    return _face(out, [(195, 270), (325, 270)], 40, (260, 395), 80, sleepy=True)


def kiki_scoiattola():
    img = _canvas(CW, CH); d = ImageDraw.Draw(img)
    fur, light, dark = (235, 130, 60, 255), (255, 225, 180, 255), (200, 100, 40, 255)
    # coda enorme
    _ell(d, [300, 120, 520, 700], dark)
    d.ellipse(_s([345, 180, 480, 640]), fill=fur)
    _ell(d, [70, 400, 390, 750], fur)                         # corpo
    d.ellipse(_s([140, 470, 320, 740]), fill=light)
    for x in (110, 330):                                      # orecchie a punta
        _poly(d, [(x - 45, 190), (x, 70), (x + 45, 190)], fur)
    _ell(d, [40, 130, 400, 470], fur)                         # testa
    _ell(d, [110, 300, 330, 460], light)
    d.ellipse(_s([200, 320, 240, 350]), fill=OUT)
    _ell(d, [150, 520, 240, 600], (170, 110, 60, 255))        # ghianda in mano
    _poly(d, [(150, 540), (240, 540), (225, 505), (165, 505)], (120, 80, 40, 255))
    _cheeks(d, [(110, 355), (330, 355)], 30)
    out = _down(img)
    return _face(out, [(165, 280), (275, 280)], 46, (220, 405), 70, look=(0.2, 0))


# ------------------------------------------------------------ C: nuvola + stellina
def nuvolo_nuvola():
    global SLEEPY_LID
    img = _canvas(CW, CH); d = ImageDraw.Draw(img)
    wh = (245, 248, 255, 255)
    blobs = [(130, 330, 120), (260, 270, 150), (390, 330, 120), (80, 460, 90), (440, 460, 90), (260, 470, 170)]
    for x, y, r in blobs:  # contorno
        d.ellipse(_s([x - r - 5, y - r - 5, x + r + 5, y + r + 5]), fill=OUT)
    for x, y, r in blobs:
        d.ellipse(_s([x - r, y - r, x + r, y + r]), fill=wh)
    for k, x in enumerate((140, 260, 380)):  # goccioline di pioggia
        _poly(d, [(x, 660 + k % 2 * 30), (x - 18, 700 + k % 2 * 30), (x + 18, 700 + k % 2 * 30)], (110, 180, 255, 255), lw=5)
    _cheeks(d, [(150, 450), (370, 450)], 36)
    out = _down(img)
    SLEEPY_LID = wh
    return _face(out, [(200, 380), (320, 380)], 44, (260, 500), 80, sleepy=True)


def stella_stellina():
    img = _canvas(CW, CH); d = ImageDraw.Draw(img)
    cx, cy, R, r = 260, 400, 250, 120
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rad = R if i % 2 == 0 else r
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    _poly(d, pts, (255, 210, 60, 255), lw=10)
    d.polygon(_s([(cx, cy - R + 40), (cx - 30, cy - 40), (cx + 10, cy - 60)]), fill=(255, 240, 150, 255))
    for sx, sy in ((60, 120), (450, 140), (470, 650)):        # scintille
        d.line(_s([sx - 20, sy, sx + 20, sy]), fill=(255, 210, 60, 255), width=7 * SS)
        d.line(_s([sx, sy - 20, sx, sy + 20]), fill=(255, 210, 60, 255), width=7 * SS)
    _cheeks(d, [(185, 450), (335, 450)], 30)
    out = _down(img)
    return _face(out, [(215, 385), (305, 385)], 40, (260, 475), 64)


COPPIE = [
    ("A", "Bruno l'orso pigrone", bruno_orso, "Pina la pinguina curiosa", pina_pinguina, (250, 235, 215)),
    ("B", "Otto il bradipo pigrone", otto_bradipo, "Kiki la scoiattola scatenata", kiki_scoiattola, (225, 245, 225)),
    ("C", "Nuvolo la nuvola pigrona", nuvolo_nuvola, "Stella la stellina entusiasta", stella_stellina, (215, 230, 255)),
]

if __name__ == "__main__":
    import sys
    from PIL import ImageFont
    f = ImageFont.truetype("assets/fonts/Inter-ExtraBold.otf", 46)
    fs = ImageFont.truetype("assets/fonts/Inter-Bold.otf", 32)
    sheet = Image.new("RGB", (3 * 1100 + 40, 1000), (255, 255, 255))
    for i, (lett, n1, f1, n2, f2, bgc) in enumerate(COPPIE):
        panel = Image.new("RGBA", (1080, 980), bgc + (255,))
        pd = ImageDraw.Draw(panel)
        pd.text((540, 50), f"COPPIA {lett}", font=f, fill=(8, 6, 12), anchor="mm")
        panel.alpha_composite(f1(), (10, 110))
        panel.alpha_composite(f2(), (550, 110))
        pd.text((280, 920), n1, font=fs, fill=(8, 6, 12), anchor="mm")
        pd.text((810, 920), n2, font=fs, fill=(8, 6, 12), anchor="mm")
        sheet.paste(panel.convert("RGB"), (10 + i * 1110, 10))
    sheet.save(sys.argv[1] if len(sys.argv) > 1 else "proposte.png")
