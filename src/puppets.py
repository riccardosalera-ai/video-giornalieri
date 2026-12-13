"""Marionette a pezzi disegnate con il codice: sempre identiche, zero costi.

Ogni personaggio e' un insieme di sprite RGBA (corpo, occhi aperti/chiusi,
bocche) disegnati a risoluzione doppia e poi ridotti per avere bordi morbidi.
"""
from PIL import Image, ImageDraw

SS = 2  # supersampling
PAD = 230  # spazio sopra la testa per i cappelli
OUT = (8, 6, 12, 255)  # contorno
LW = 9  # spessore contorno (a risoluzione finale)


def _canvas(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def _s(v):
    if isinstance(v, (list, tuple)):
        return [_s(x) if isinstance(x, (list, tuple)) else x * SS for x in v]
    return v * SS


def _down(img):
    return img.resize((img.width // SS, img.height // SS), Image.LANCZOS)


def _poly(d, pts, fill, lw=LW):
    pts = [(x * SS, y * SS) for x, y in pts]
    d.polygon(pts, fill=fill)
    d.line(pts + [pts[0]], fill=OUT, width=lw * SS, joint="curve")


def _ell(d, box, fill, lw=LW):
    d.ellipse(_s(box), fill=fill, outline=OUT, width=lw * SS)


def _rrect(d, box, r, fill, lw=LW):
    d.rounded_rectangle(_s(box), radius=r * SS, fill=fill, outline=OUT, width=lw * SS)


# --------------------------------------------------------------------------
# Occhi e bocche condivisi (stile coerente tra i personaggi)
# --------------------------------------------------------------------------
def eyes(w, h, centers, r, look=(0, 0), closed=False, lid=0.0, brow=None, lashes=False):
    """brow: None | 'grumpy' | 'happy' ; lid: 0..1 palpebra calata (aria assonnata)."""
    img = _canvas(w, h)
    d = ImageDraw.Draw(img)
    for i, (cx, cy) in enumerate(centers):
        if closed:
            d.arc(_s([cx - r, cy - r * 0.6, cx + r, cy + r * 0.9]), 200, 340, fill=OUT, width=LW * SS)
            continue
        _ell(d, [cx - r, cy - r * 1.15, cx + r, cy + r * 1.15], (255, 255, 255, 255), lw=7)
        pr = r * 0.48
        px, py = cx + look[0] * r * 0.35, cy + look[1] * r * 0.35
        d.ellipse(_s([px - pr, py - pr, px + pr, py + pr]), fill=OUT)
        d.ellipse(_s([px - pr * 0.1, py - pr * 0.75, px + pr * 0.55, py - pr * 0.1]), fill=(255, 255, 255, 255))
        d.ellipse(_s([px - pr * 0.6, py + pr * 0.2, px - pr * 0.25, py + pr * 0.55]), fill=(255, 255, 255, 255))
        if lid > 0:
            top = cy - r * 1.15
            d.chord(_s([cx - r, top, cx + r, cy + r * 1.15]), 180, 360, fill=None)
            d.rectangle(_s([cx - r - 2, top - 2, cx + r + 2, top + (r * 2.3) * lid]), fill=(0, 0, 0, 0))
        if lashes:
            sgn = -1 if i == 0 else 1
            for k in range(3):
                x0 = cx + sgn * (r * 0.35 + k * r * 0.3)
                y0 = cy - r * 1.0 + k * r * 0.18
                d.line(_s([x0, y0, x0 + sgn * r * 0.35, y0 - r * 0.35]), fill=OUT, width=6 * SS)
        if brow:
            sgn = 1 if i == 0 else -1
            y = cy - r * 1.55
            if brow == "grumpy":
                d.line(_s([cx - r * 1.0, y - sgn * r * 0.25, cx + r * 1.0, y + sgn * r * 0.25]), fill=OUT, width=12 * SS)
            else:
                d.arc(_s([cx - r, y - r * 0.2, cx + r, y + r * 0.8]), 200, 340, fill=OUT, width=10 * SS)
    # palpebre: le ridisegno sopra con il colore pelle nel personaggio
    return _down(img)


def mouth(w, h, cx, cy, mw, openness, smile=0.0, tongue=(235, 90, 110, 255)):
    """openness 0..1 ; smile -1 (broncio) .. 1 (sorriso)."""
    img = _canvas(w, h)
    d = ImageDraw.Draw(img)
    if openness < 0.08:
        if smile >= 0:
            d.arc(_s([cx - mw / 2, cy - mw * 0.25 * (1 + smile), cx + mw / 2, cy + mw * 0.25 * (1 + smile)]), 20, 160, fill=OUT, width=LW * SS)
        else:
            d.arc(_s([cx - mw / 2, cy, cx + mw / 2, cy + mw * 0.5]), 200, 340, fill=OUT, width=LW * SS)
    else:
        oh = mw * (0.25 + 0.6 * openness)
        top = cy - oh * 0.3
        box = [cx - mw / 2, top, cx + mw / 2, top + oh]
        mask = Image.new("L", img.size, 0)
        md = ImageDraw.Draw(mask)
        if smile > 0:  # bocca a "D" rovesciata: piatta sopra, tonda sotto
            md.chord(_s([box[0], box[1] - oh, box[2], box[3]]), 0, 180, fill=255)
        else:
            md.ellipse(_s(box), fill=255)
        inner = Image.new("RGBA", img.size, (70, 18, 30, 255))
        idr = ImageDraw.Draw(inner)
        tw = mw * 0.6
        idr.ellipse(_s([cx - tw / 2, box[3] - oh * 0.45, cx + tw / 2, box[3] + oh * 0.35]), fill=tongue)
        idr.rectangle(_s([cx - mw * 0.32, box[1] - 2, cx + mw * 0.32, box[1] + oh * 0.16]), fill=(255, 255, 255, 255))
        img.paste(inner, (0, 0), mask)
        if smile > 0:
            d.chord(_s([box[0], box[1] - oh, box[2], box[3]]), 0, 180, outline=OUT, width=LW * SS)
        else:
            d.ellipse(_s(box), outline=OUT, width=LW * SS)
    return _down(img)


# --------------------------------------------------------------------------
# GINO: moka sarcastica, sempre assonnata
# --------------------------------------------------------------------------
GINO_W, GINO_H = 520, 760


def gino_body():
    img = _canvas(GINO_W, GINO_H)
    d = ImageDraw.Draw(img)
    steel, steel_d, steel_l = (176, 184, 196, 255), (120, 128, 142, 255), (225, 230, 238, 255)
    # manico
    d.rounded_rectangle(_s([395, 150, 500, 430]), radius=40 * SS, fill=(30, 26, 30, 255), outline=OUT, width=LW * SS)
    d.rounded_rectangle(_s([420, 190, 470, 390]), radius=22 * SS, fill=(0, 0, 0, 0), outline=OUT, width=LW * SS)
    # beccuccio
    _poly(d, [(95, 170), (40, 120), (70, 110), (135, 165)], steel)
    # parte alta (bricco)
    _poly(d, [(110, 110), (410, 110), (380, 400), (140, 400)], steel)
    d.polygon(_s([(150, 125), (205, 125), (185, 390), (160, 390)]), fill=steel_l)
    # coperchio + pomello
    _poly(d, [(95, 90), (425, 90), (405, 125), (115, 125)], steel_d)
    _ell(d, [225, 40, 295, 95], (30, 26, 30, 255))
    # cintura
    _poly(d, [(120, 395), (400, 395), (410, 440), (110, 440)], steel_d)
    # caldaia (faccia)
    _poly(d, [(110, 440), (410, 440), (455, 735), (65, 735)], steel)
    d.polygon(_s([(130, 455), (185, 455), (150, 720), (95, 720)]), fill=steel_l)
    # piedini con scarpe
    for x in (165, 355):
        d.rounded_rectangle(_s([x - 62, 722, x + 62, 756]), radius=20 * SS, fill=(200, 60, 60, 255), outline=OUT, width=LW * SS)
    # braccine con guanti bianchi (una sulla pancia, una che saluta)
    d.line(_s([(92, 610), (30, 650), (35, 690)]), fill=OUT, width=14 * SS, joint="curve")
    _ell(d, [2, 668, 62, 726], (255, 255, 255, 255), lw=7)
    d.line(_s([(430, 610), (490, 560), (485, 500)]), fill=OUT, width=14 * SS, joint="curve")
    _ell(d, [455, 450, 517, 512], (255, 255, 255, 255), lw=7)
    return _down(img)


GINO_EYES = [(200, 540), (322, 540)]


def mustache():
    img = _canvas(GINO_W, GINO_H)
    d = ImageDraw.Draw(img)
    brown = (70, 40, 30, 255)
    for sgn in (-1, 1):
        cx = 262 + sgn * 52
        d.ellipse(_s([cx - 58, 598, cx + 58, 640]), fill=brown, outline=OUT, width=6 * SS)
        tip = 262 + sgn * 118
        d.ellipse(_s([tip - 22, 566, tip + 22, 604]), fill=brown, outline=OUT, width=6 * SS)
        d.ellipse(_s([tip - 10 - sgn * 8, 584, tip + 10 - sgn * 8, 600]), fill=(0, 0, 0, 0))
    d.ellipse(_s([240, 596, 284, 628]), fill=brown)
    return _down(img)


GINO_ANCHORS = {"testa": (260, 92, 340), "occhi": GINO_EYES, "raggio": 50, "collo": (260, 418, 300), "medaglia": (330, 250, 0)}


def sleepy_lids(w, h, centers, r, color):
    img = _canvas(w, h)
    d = ImageDraw.Draw(img)
    for cx, cy in centers:
        d.chord(_s([cx - r - 2, cy - r * 1.2, cx + r + 2, cy + r * 0.75]), 180, 360, fill=color, outline=OUT, width=7 * SS)
    return _down(img)


def gino_parts(accessori=()):
    import accessories
    parts = {"body": gino_body()}
    parts["body"].alpha_composite(_cheeks(GINO_W, GINO_H, [(150, 640), (375, 640)], 40))
    parts["eyes_open"] = eyes(GINO_W, GINO_H, GINO_EYES, 50, look=(0.15, 0.15), brow="happy")
    parts["eyes_closed"] = eyes(GINO_W, GINO_H, GINO_EYES, 50, closed=True, brow="happy")
    lids = sleepy_lids(GINO_W, GINO_H, GINO_EYES, 50, (160, 168, 182, 255))  # palpebre da pigrone
    lids.alpha_composite(mustache())
    parts["lids"] = lids
    parts["over"] = mustache()  # il baffo resta anche quando chiude gli occhi
    for k, o in (("m0", 0.0), ("m1", 0.45), ("m2", 1.0)):
        parts[k] = mouth(GINO_W, GINO_H, 262, 668, 100, o, smile=0.8)
    parts["acc"] = accessories.layer(accessori, GINO_W, GINO_H + PAD, _shift(GINO_ANCHORS))
    return parts


def _cheeks(w, h, centers, r):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for cx, cy in centers:
        d.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6], fill=(255, 120, 140, 150))
    return img


# --------------------------------------------------------------------------
# LIA: cactus entusiasta e curiosissima
# --------------------------------------------------------------------------
LIA_W, LIA_H = 520, 800


def lia_flower():
    import math
    img = _canvas(LIA_W, LIA_H)
    d = ImageDraw.Draw(img)
    for ang in range(0, 360, 60):
        a = math.radians(ang)
        cx, cy = 260 + 48 * math.cos(a), 95 + 48 * math.sin(a)
        _ell(d, [cx - 38, cy - 38, cx + 38, cy + 38], (255, 110, 160, 255), lw=7)
    _ell(d, [232, 67, 288, 123], (255, 210, 70, 255), lw=7)
    return _down(img)


def lia_body():
    img = _canvas(LIA_W, LIA_H)
    d = ImageDraw.Draw(img)
    green, green_l, green_d = (88, 190, 110, 255), (140, 220, 150, 255), (50, 140, 80, 255)
    # braccia
    _rrect(d, [40, 300, 130, 520], 45, green)
    _rrect(d, [40, 470, 190, 545], 37, green)
    _rrect(d, [390, 220, 480, 440], 45, green)
    _rrect(d, [330, 395, 480, 470], 37, green)
    # corpo
    _rrect(d, [130, 120, 390, 640], 130, green)
    d.rounded_rectangle(_s([165, 160, 215, 560]), radius=25 * SS, fill=green_l)
    # spine
    for x, y in [(150, 250), (370, 300), (160, 420), (365, 500), (250, 150), (300, 590), (60, 360), (460, 280)]:
        d.line(_s([x, y, x - 14, y - 14]), fill=OUT, width=4 * SS)
        d.line(_s([x, y, x + 14, y - 14]), fill=OUT, width=4 * SS)
    # vaso
    _poly(d, [(100, 600), (420, 600), (390, 790), (130, 790)], (214, 112, 70, 255))
    _rrect(d, [85, 585, 435, 650], 14, (232, 132, 86, 255))
    # guance
    for cx in (195, 325):
        d.ellipse(_s([cx - 30, 435, cx + 30, 465]), fill=(255, 120, 150, 150))
    return _down(img)


LIA_EYES = [(205, 325), (315, 325)]


LIA_ANCHORS = {"testa": (260, 150, 270), "occhi": [(205, 325), (315, 325)], "raggio": 52, "collo": (260, 600, 330)}


def lia_parts(accessori=()):
    import accessories
    body = lia_body()
    if not set(accessori or ()) & accessories.CAPPELLI:
        flower = lia_flower()
        flower.alpha_composite(body)
        body = flower
    parts = {"body": body}
    parts["eyes_open"] = eyes(LIA_W, LIA_H, LIA_EYES, 52, look=(-0.15, 0.05), brow="happy")
    parts["eyes_closed"] = eyes(LIA_W, LIA_H, LIA_EYES, 52, closed=True, brow="happy")
    fr = ImageDraw.Draw(parts["body"])
    for x, y in [(180, 420), (196, 432), (172, 438), (340, 420), (324, 432), (348, 438)]:
        fr.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(40, 110, 60, 255))
    parts["lids"] = None
    for k, o in (("m0", 0.0), ("m1", 0.5), ("m2", 1.0)):
        parts[k] = mouth(LIA_W, LIA_H, 260, 450, 100, o, smile=0.8)
    parts["acc"] = accessories.layer(accessori, LIA_W, LIA_H + PAD, _shift(LIA_ANCHORS))
    return parts


# --------------------------------------------------------------------------
# TINA: tazzina da caffe', inviata speciale (compare solo in alcune notizie)
# --------------------------------------------------------------------------
TINA_W, TINA_H = 420, 520
TINA_EYES = [(170, 300), (250, 300)]
TINA_ANCHORS = {"testa": (210, 175, 300), "occhi": TINA_EYES, "raggio": 34, "collo": (210, 190, 280), "medaglia": (115, 365, 0)}


def tina_body():
    img = _canvas(TINA_W, TINA_H)
    d = ImageDraw.Draw(img)
    white, blue = (252, 252, 255, 255), (70, 130, 220, 255)
    _ell(d, [20, 440, 400, 510], white)                                   # piattino
    d.ellipse(_s([120, 455, 300, 495]), fill=(225, 230, 240, 255))
    d.rounded_rectangle(_s([320, 240, 400, 360]), radius=40 * SS, fill=white, outline=OUT, width=LW * SS)  # manico
    d.rounded_rectangle(_s([340, 265, 380, 335]), radius=20 * SS, fill=(0, 0, 0, 0), outline=OUT, width=LW * SS)
    _poly(d, [(60, 180), (360, 180), (330, 450), (90, 450)], white)       # tazza
    d.polygon(_s([(66, 230), (354, 230), (350, 262), (70, 262)]), fill=blue)
    _ell(d, [55, 155, 365, 210], (110, 60, 35, 255))                      # caffe'
    d.ellipse(_s([110, 168, 200, 190]), fill=(170, 110, 70, 255))
    # microfono da inviata
    d.line(_s([(70, 400), (20, 330)]), fill=OUT, width=12 * SS)
    _ell(d, [-5, 270, 55, 335], (60, 60, 70, 255), lw=6)
    _rrect(d, [10, 330, 50, 360], 6, (230, 60, 70, 255), lw=4)
    for cx in (130, 290):
        d.ellipse(_s([cx - 28, 345, cx + 28, 372]), fill=(255, 120, 150, 150))
    return _down(img)


def tina_parts(accessori=()):
    import accessories
    parts = {"body": tina_body()}
    parts["eyes_open"] = eyes(TINA_W, TINA_H, TINA_EYES, 34, look=(-0.2, 0), brow="happy")
    parts["eyes_closed"] = eyes(TINA_W, TINA_H, TINA_EYES, 34, closed=True, brow="happy")
    parts["lids"] = None
    for k, o in (("m0", 0.0), ("m1", 0.5), ("m2", 1.0)):
        parts[k] = mouth(TINA_W, TINA_H, 210, 385, 70, o, smile=0.8)
    parts["acc"] = accessories.layer(accessori, TINA_W, TINA_H + PAD, _shift(TINA_ANCHORS))
    return parts


# --------------------------------------------------------------------------
# LAMPO: lampadina comica, racconta la freddura del giorno (si accende alla battuta)
# --------------------------------------------------------------------------
LAMPO_W, LAMPO_H = 480, 800
LAMPO_EYES = [(190, 250), (290, 250)]
LAMPO_ANCHORS = {"testa": (240, 70, 300), "occhi": LAMPO_EYES, "raggio": 46, "collo": (240, 560, 200), "medaglia": (240, 600, 0)}


def lampo_body(acceso=False):
    import math
    img = _canvas(LAMPO_W, LAMPO_H)
    d = ImageDraw.Draw(img)
    vetro = (255, 236, 120, 255) if acceso else (255, 224, 96, 255)
    if acceso:  # alone di luce
        halo = Image.new("RGBA", img.size, (0, 0, 0, 0))
        hd = ImageDraw.Draw(halo)
        for k in range(8, 0, -1):
            r = 196 + k * 5
            hd.ellipse(_s([240 - r, 230 - r, 240 + r, 230 + r]), fill=(255, 240, 150, 12))
        for ang in range(0, 360, 30):
            a = math.radians(ang)
            hd.line(_s([240 + 208 * math.cos(a), 230 + 208 * math.sin(a), 240 + 236 * math.cos(a), 230 + 236 * math.sin(a)]),
                    fill=(255, 215, 60, 255), width=12 * SS)
        img.alpha_composite(halo)
    # gambe e scarpe
    for x in (190, 290):
        d.line(_s([(x, 660), (x, 735)]), fill=OUT, width=14 * SS)
        d.rounded_rectangle(_s([x - 52, 722, x + 48, 760]), radius=18 * SS, fill=(60, 120, 230, 255), outline=OUT, width=LW * SS)
    # attacco a vite
    for i, y in enumerate(range(530, 650, 30)):
        _rrect(d, [160 + i * 4, y, 320 - i * 4, y + 34], 14, (170, 175, 190, 255) if i % 2 else (205, 210, 222, 255), lw=7)
    _ell(d, [200, 638, 280, 680], (60, 60, 70, 255), lw=7)
    # vetro: testa tonda + collo
    _poly(d, [(150, 360), (330, 360), (305, 535), (175, 535)], vetro)
    _ell(d, [45, 30, 435, 430], vetro)
    d.polygon(_s([(160, 350), (320, 350), (300, 520), (180, 520)]), fill=vetro)
    d.ellipse(_s([95, 80, 170, 200]), fill=(255, 250, 215, 255))  # riflesso
    # filamento a ricciolo, come un ciuffo
    d.arc(_s([200, 60, 250, 110]), 180, 360, fill=(200, 120, 30, 255), width=6 * SS)
    d.arc(_s([240, 60, 290, 110]), 180, 360, fill=(200, 120, 30, 255), width=6 * SS)
    # braccia con guanti, una tiene il microfono
    d.line(_s([(110, 380), (55, 450), (70, 500)]), fill=OUT, width=14 * SS, joint="curve")
    _ell(d, [40, 480, 100, 540], (255, 255, 255, 255), lw=7)
    d.line(_s([(370, 380), (425, 440), (420, 470)]), fill=OUT, width=14 * SS, joint="curve")
    d.line(_s([(420, 470), (440, 400)]), fill=OUT, width=10 * SS)
    _ell(d, [415, 350, 470, 410], (60, 60, 70, 255), lw=6)
    _ell(d, [390, 445, 450, 505], (255, 255, 255, 255), lw=7)
    for cx in (150, 330):
        d.ellipse(_s([cx - 32, 300, cx + 32, 334]), fill=(255, 140, 120, 150))
    return _down(img)


def lampo_parts(accessori=(), acceso=False):
    import accessories
    parts = {"body": lampo_body(acceso)}
    parts["eyes_open"] = eyes(LAMPO_W, LAMPO_H, LAMPO_EYES, 46, look=(0.1, 0), brow="happy")
    parts["eyes_closed"] = eyes(LAMPO_W, LAMPO_H, LAMPO_EYES, 46, closed=True, brow="happy")
    parts["lids"] = None
    for k, o in (("m0", 0.0), ("m1", 0.5), ("m2", 1.0)):
        parts[k] = mouth(LAMPO_W, LAMPO_H, 240, 335, 95, o, smile=0.9)
    parts["acc"] = accessories.layer(accessori, LAMPO_W, LAMPO_H + PAD, _shift(LAMPO_ANCHORS))
    return parts


# --------------------------------------------------------------------------
# DADO: presentatore del quiz del giorno
# --------------------------------------------------------------------------
DADO_W, DADO_H = 520, 780
DADO_EYES = [(205, 330), (315, 330)]
DADO_ANCHORS = {"testa": (240, 120, 330), "occhi": DADO_EYES, "raggio": 46, "collo": (250, 545, 260), "medaglia": (330, 470, 0)}


def dado_body():
    img = _canvas(DADO_W, DADO_H)
    d = ImageDraw.Draw(img)
    white, top, side, red = (252, 250, 245, 255), (235, 232, 225, 255), (205, 200, 195, 255), (225, 50, 60, 255)
    # gambe e scarpe
    for x in (200, 300):
        d.line(_s([(x, 600), (x, 720)]), fill=OUT, width=14 * SS)
        d.rounded_rectangle(_s([x - 50, 708, x + 50, 748]), radius=18 * SS, fill=(40, 40, 50, 255), outline=OUT, width=LW * SS)
    # cubo: lato, sopra, fronte
    _poly(d, [(420, 200), (480, 140), (480, 520), (420, 590)], side)
    _poly(d, [(80, 200), (140, 140), (480, 140), (420, 200)], top)
    _rrect(d, [70, 190, 430, 600], 50, white)
    for x, y in [(190, 160), (280, 170), (370, 160)]:          # puntini sopra
        d.ellipse(_s([x - 14, y - 8, x + 14, y + 8]), fill=red)
    for x, y in [(450, 260), (450, 470)]:                      # puntini di lato
        d.ellipse(_s([x - 10, y - 18, x + 10, y + 18]), fill=red)
    d.ellipse(_s([110, 225, 140, 255]), fill=red)               # un puntino in fronte, come un neo
    # papillon
    _poly(d, [(250, 600), (190, 570), (190, 640)], red, lw=7)
    _poly(d, [(250, 600), (310, 570), (310, 640)], red, lw=7)
    _ell(d, [232, 585, 268, 618], (180, 30, 40, 255), lw=6)
    # braccia: una tiene il cartellino del quiz
    d.line(_s([(75, 430), (25, 480), (40, 530)]), fill=OUT, width=14 * SS, joint="curve")
    _rrect(d, [-5, 380, 70, 480], 10, (70, 120, 235, 255), lw=6)
    d.text((18 * SS, 395 * SS), "?", fill=(255, 255, 255, 255), font=_font(70 * SS))
    _ell(d, [10, 505, 70, 565], (255, 255, 255, 255), lw=7)
    d.line(_s([(430, 430), (490, 380), (485, 330)]), fill=OUT, width=14 * SS, joint="curve")
    _ell(d, [455, 280, 517, 342], (255, 255, 255, 255), lw=7)
    for cx in (155, 365):
        d.ellipse(_s([cx - 30, 415, cx + 30, 448]), fill=(255, 120, 140, 150))
    return _down(img)


def _font(size):
    import os
    from PIL import ImageFont
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/fonts/Inter-ExtraBold.otf")
    return ImageFont.truetype(p, size)


def dado_parts(accessori=()):
    import accessories
    parts = {"body": dado_body()}
    parts["eyes_open"] = eyes(DADO_W, DADO_H, DADO_EYES, 46, look=(0, 0.1), brow="happy")
    parts["eyes_closed"] = eyes(DADO_W, DADO_H, DADO_EYES, 46, closed=True, brow="happy")
    parts["lids"] = None
    for k, o in (("m0", 0.0), ("m1", 0.5), ("m2", 1.0)):
        parts[k] = mouth(DADO_W, DADO_H, 260, 470, 105, o, smile=0.9)
    parts["acc"] = accessories.layer(accessori, DADO_W, DADO_H + PAD, _shift(DADO_ANCHORS))
    return parts


def _shift(a):
    extra = {"medaglia": (a["medaglia"][0], a["medaglia"][1] + PAD, 0)} if "medaglia" in a else {}
    return {**extra, "testa": (a["testa"][0], a["testa"][1] + PAD, a["testa"][2]),
            "occhi": [(x, y + PAD) for x, y in a["occhi"]], "raggio": a["raggio"],
            "collo": (a["collo"][0], a["collo"][1] + PAD, a["collo"][2])}


def compose(parts, mouth="m1", blink=False):
    """Immagine completa del personaggio, con PAD pixel liberi sopra per i cappelli."""
    body = parts["body"]
    img = Image.new("RGBA", (body.width, body.height + PAD), (0, 0, 0, 0))
    img.alpha_composite(body, (0, PAD))
    img = _Off(img)
    img.add(parts["eyes_closed" if blink else "eyes_open"])
    if parts.get("lids") is not None and not blink:
        img.add(parts["lids"])
    if parts.get("over") is not None:
        img.add(parts["over"])
    img.add(parts[mouth])
    out = img.img
    if parts.get("acc") is not None:
        out.alpha_composite(parts["acc"])
    return out


class _Off:
    def __init__(self, img):
        self.img = img

    def add(self, layer):
        self.img.alpha_composite(layer, (0, PAD))


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "cast.png"
    sheet = Image.new("RGBA", (1560, 900), (255, 244, 225, 255))
    sheet.alpha_composite(compose(gino_parts()), (40, 80))
    sheet.alpha_composite(compose(lia_parts()), (560, 60))
    sheet.alpha_composite(compose(tina_parts()), (1100, 340))
    sheet.save(out)
