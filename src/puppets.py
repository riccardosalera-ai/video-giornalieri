"""Marionette a pezzi disegnate con il codice: sempre identiche, zero costi.

Ogni personaggio e' un insieme di sprite RGBA (corpo, occhi aperti/chiusi,
bocche) disegnati a risoluzione doppia e poi ridotti per avere bordi morbidi.
"""
from PIL import Image, ImageDraw

SS = 2  # supersampling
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


def gino_parts():
    parts = {"body": gino_body()}
    parts["body"].alpha_composite(_cheeks(GINO_W, GINO_H, [(150, 640), (375, 640)], 40))
    parts["eyes_open"] = eyes(GINO_W, GINO_H, GINO_EYES, 50, look=(0.15, 0.05), brow="happy")
    parts["eyes_closed"] = eyes(GINO_W, GINO_H, GINO_EYES, 50, closed=True, brow="happy")
    parts["lids"] = mustache()  # disegnati sopra gli occhi: qui il baffo
    for k, o in (("m0", 0.0), ("m1", 0.45), ("m2", 1.0)):
        parts[k] = mouth(GINO_W, GINO_H, 262, 668, 100, o, smile=0.8)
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
    # fiore
    for ang in range(0, 360, 60):
        import math
        a = math.radians(ang)
        cx, cy = 260 + 48 * math.cos(a), 95 + 48 * math.sin(a)
        _ell(d, [cx - 38, cy - 38, cx + 38, cy + 38], (255, 110, 160, 255), lw=7)
    _ell(d, [232, 67, 288, 123], (255, 210, 70, 255), lw=7)
    # vaso
    _poly(d, [(100, 600), (420, 600), (390, 790), (130, 790)], (214, 112, 70, 255))
    _rrect(d, [85, 585, 435, 650], 14, (232, 132, 86, 255))
    # guance
    for cx in (195, 325):
        d.ellipse(_s([cx - 30, 435, cx + 30, 465]), fill=(255, 120, 150, 150))
    return _down(img)


LIA_EYES = [(205, 325), (315, 325)]


def lia_parts():
    parts = {"body": lia_body()}
    parts["eyes_open"] = eyes(LIA_W, LIA_H, LIA_EYES, 52, look=(-0.15, 0.05), brow="happy")
    parts["eyes_closed"] = eyes(LIA_W, LIA_H, LIA_EYES, 52, closed=True, brow="happy")
    fr = ImageDraw.Draw(parts["body"])
    for x, y in [(180, 420), (196, 432), (172, 438), (340, 420), (324, 432), (348, 438)]:
        fr.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(40, 110, 60, 255))
    parts["lids"] = None
    for k, o in (("m0", 0.0), ("m1", 0.5), ("m2", 1.0)):
        parts[k] = mouth(LIA_W, LIA_H, 260, 450, 100, o, smile=0.8)
    return parts


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "cast.png"
    g, l = gino_parts(), lia_parts()
    sheet = Image.new("RGBA", (1200, 900), (255, 244, 225, 255))
    for p, x in ((g, 60), (l, 640)):
        for k in ("body", "eyes_open", "lids", "m1"):
            if p.get(k) is not None:
                sheet.alpha_composite(p[k], (x, 60))
    sheet.save(out)
