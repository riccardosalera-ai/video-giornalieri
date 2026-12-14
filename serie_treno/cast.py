"""Tavola del cast: python serie_treno/cast.py uscita.png"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

import personaggi as P

HERE = os.path.dirname(os.path.abspath(__file__))
NOMI = {"TIC": "Tic", "FIAMMETTA": "Fiammetta", "OMBRELLO": "Sig. Ombrello", "MESTOLO": "Chef Mestolo",
        "PIUMA": "Sig.ra Piuma", "TOMO": "Prof. Tomo", "BORTOLO": "Bortolo", "FONO": "Maestro Fonò",
        "LENTE": "Astronoma Lente"}
CW, CH = 560, 760


def main(out):
    tav = Image.new("RGBA", (CW * 3, CH * 3 + 140), (34, 26, 52, 255))
    d = ImageDraw.Draw(tav)
    tit = ImageFont.truetype(os.path.join(HERE, "font", "AbrilFatface-Regular.ttf"), 78)
    fo = ImageFont.truetype(os.path.join(HERE, "font", "SpecialElite-Regular.ttf"), 40)
    d.text((tav.width // 2, 75), "L'ultimo treno per Fondovalle", font=tit, fill=(246, 214, 140), anchor="mm")
    for i, (k, fn) in enumerate(P.PERSONAGGI.items()):
        x0, y0 = (i % 3) * CW, 140 + (i // 3) * CH
        posa = {"t": 0.6, "scala": 0.85, "espr": "neutro", "braccia": "giu"}
        posa["senza_formina"] = True  # la tavola non deve svelare l indizio
        if k == "FIAMMETTA":
            posa["braccia"] = "lanterna"
        im, (ax, ay) = fn(posa)
        x, y = x0 + CW // 2 - ax, y0 + CH - 90 - ay
        tav.alpha_composite(im, (max(x0, x), max(y0, y)))
        d.text((x0 + CW // 2, y0 + CH - 45), NOMI[k], font=fo, fill=(250, 236, 200), anchor="mm")
    tav.convert("RGB").save(out)


if __name__ == "__main__":
    main(sys.argv[1])
