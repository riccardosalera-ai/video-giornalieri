"""Accessori a tema da mettere ai personaggi (cappelli, occhiali, sciarpe...).

Ogni personaggio definisce dei punti di aggancio:
  testa: (cx, y_base, larghezza)  -> dove poggia un cappello
  occhi: [(x, y), (x, y)], raggio
  collo: (cx, y, larghezza)       -> sciarpa, papillon
"""
from PIL import Image, ImageDraw

SS = 2
OUT = (8, 6, 12, 255)


def _c(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def _down(img):
    return img.resize((img.width // SS, img.height // SS), Image.LANCZOS)


class P:
    """Piccolo aiuto per disegnare in coordinate finali con supersampling."""
    def __init__(self, img):
        self.d = ImageDraw.Draw(img)

    def ell(self, b, fill, lw=7):
        self.d.ellipse([v * SS for v in b], fill=fill, outline=OUT if lw else None, width=lw * SS)

    def rect(self, b, fill, r=0, lw=7):
        self.d.rounded_rectangle([v * SS for v in b], radius=r * SS, fill=fill, outline=OUT if lw else None, width=lw * SS)

    def poly(self, pts, fill, lw=7):
        pts = [(x * SS, y * SS) for x, y in pts]
        self.d.polygon(pts, fill=fill)
        if lw:
            self.d.line(pts + [pts[0]], fill=OUT, width=lw * SS, joint="curve")

    def line(self, pts, fill=OUT, w=7):
        self.d.line([(x * SS, y * SS) for x, y in pts], fill=fill, width=w * SS, joint="curve")

    def chord(self, b, a0, a1, fill, lw=7):
        self.d.chord([v * SS for v in b], a0, a1, fill=fill, outline=OUT if lw else None, width=lw * SS)


# ------------------------------------------------------------------ cappelli
def cappello_chef(p, a):
    cx, y, w = a["testa"]
    p.rect([cx - w * 0.32, y - 70, cx + w * 0.32, y + 5], (255, 255, 255, 255), r=8)
    for dx in (-0.28, 0, 0.28):
        p.ell([cx + dx * w - 70, y - 190, cx + dx * w + 70, y - 50], (255, 255, 255, 255))
    p.rect([cx - w * 0.3, y - 85, cx + w * 0.3, y - 55], (255, 255, 255, 255), lw=0)


def casco_astronauta(p, a):
    cx, y, w = a["testa"]
    p.chord([cx - w * 0.45, y - w * 0.45, cx + w * 0.45, y + w * 0.45], 180, 360, (245, 245, 250, 255))
    p.rect([cx - w * 0.47, y - 22, cx + w * 0.47, y + 12], (255, 140, 60, 255), r=10)
    p.line([(cx, y - w * 0.45), (cx + 25, y - w * 0.45 - 70)], w=6)
    p.ell([cx + 10, y - w * 0.45 - 95, cx + 45, y - w * 0.45 - 60], (255, 80, 80, 255), lw=5)


def cappello_paglia(p, a):
    cx, y, w = a["testa"]
    p.ell([cx - w * 0.62, y - 35, cx + w * 0.62, y + 25], (240, 205, 120, 255))
    p.chord([cx - w * 0.3, y - 120, cx + w * 0.3, y + 20], 180, 360, (240, 205, 120, 255))
    p.rect([cx - w * 0.3, y - 30, cx + w * 0.3, y - 8], (230, 70, 80, 255), lw=4)


def berretto_lana(p, a):
    cx, y, w = a["testa"]
    p.chord([cx - w * 0.38, y - 140, cx + w * 0.38, y + 40], 180, 360, (230, 70, 80, 255))
    p.rect([cx - w * 0.4, y - 40, cx + w * 0.4, y + 10], (255, 255, 255, 255), r=20)
    p.ell([cx - 32, y - 175, cx + 32, y - 111], (255, 255, 255, 255))


def cappello_natale(p, a):
    cx, y, w = a["testa"]
    p.poly([(cx - w * 0.36, y - 10), (cx + w * 0.36, y - 10), (cx + w * 0.5, y - 150), (cx + 10, y - 190)], (220, 40, 50, 255))
    p.rect([cx - w * 0.4, y - 40, cx + w * 0.4, y + 12], (255, 255, 255, 255), r=22)
    p.ell([cx + w * 0.5 - 30, y - 180, cx + w * 0.5 + 30, y - 120], (255, 255, 255, 255))


def tocco_laurea(p, a):
    cx, y, w = a["testa"]
    p.rect([cx - w * 0.25, y - 60, cx + w * 0.25, y + 5], (30, 30, 40, 255), r=6)
    p.poly([(cx - w * 0.48, y - 75), (cx, y - 115), (cx + w * 0.48, y - 75), (cx, y - 35)], (40, 40, 55, 255))
    p.line([(cx, y - 75), (cx + w * 0.38, y - 70), (cx + w * 0.4, y + 10)], fill=(255, 200, 60, 255), w=6)
    p.ell([cx + w * 0.4 - 12, y + 5, cx + w * 0.4 + 12, y + 35], (255, 200, 60, 255), lw=4)


def cilindro(p, a):
    cx, y, w = a["testa"]
    p.ell([cx - w * 0.42, y - 28, cx + w * 0.42, y + 18], (35, 30, 45, 255))
    p.rect([cx - w * 0.26, y - 190, cx + w * 0.26, y - 5], (35, 30, 45, 255), r=6)
    p.rect([cx - w * 0.26, y - 60, cx + w * 0.26, y - 30], (200, 40, 60, 255), lw=4)


def corona(p, a):
    cx, y, w = a["testa"]
    x0, x1 = cx - w * 0.3, cx + w * 0.3
    p.poly([(x0, y + 5), (x0, y - 90), (x0 + (x1 - x0) * 0.25, y - 40), (cx, y - 120),
            (x0 + (x1 - x0) * 0.75, y - 40), (x1, y - 90), (x1, y + 5)], (255, 205, 50, 255))
    for x in (x0, cx, x1):
        p.ell([x - 14, y - 130 + (30 if x != cx else 0), x + 14, y - 102 + (30 if x != cx else 0)], (240, 60, 90, 255), lw=4)


def casco_cantiere(p, a):
    cx, y, w = a["testa"]
    p.chord([cx - w * 0.36, y - 130, cx + w * 0.36, y + 40], 180, 360, (255, 205, 40, 255))
    p.rect([cx - w * 0.46, y - 25, cx + w * 0.46, y + 8], (255, 205, 40, 255), r=12)
    p.rect([cx - 14, y - 128, cx + 14, y - 30], (240, 180, 20, 255), lw=4)


def cuffie(p, a):
    cx, y, w = a["testa"]
    p.d.arc([(cx - w * 0.5) * SS, (y - w * 0.35) * SS, (cx + w * 0.5) * SS, (y + w * 0.55) * SS], 190, 350, fill=OUT, width=22 * SS)
    for x in (cx - w * 0.5, cx + w * 0.5):
        p.rect([x - 32, y + 20, x + 32, y + 120], (90, 120, 230, 255), r=26)


def fascia_sport(p, a):
    cx, y, w = a["testa"]
    p.rect([cx - w * 0.42, y + 20, cx + w * 0.42, y + 62], (240, 60, 70, 255), r=18)
    p.rect([cx - w * 0.42, y + 34, cx + w * 0.42, y + 48], (255, 255, 255, 255), lw=0)


# ------------------------------------------------------------------ occhi
def occhiali_sole(p, a):
    (x1, y1), (x2, y2) = a["occhi"]
    r = a["raggio"]
    for x, y in ((x1, y1), (x2, y2)):
        p.rect([x - r * 1.25, y - r * 0.9, x + r * 1.25, y + r * 0.9], (30, 30, 40, 255), r=int(r * 0.6))
        p.ell([x - r * 0.8, y - r * 0.6, x - r * 0.3, y - r * 0.2], (255, 255, 255, 140), lw=0)
    p.line([(x1 + r * 1.2, y1 - 5), (x2 - r * 1.2, y2 - 5)], w=9)


def occhiali_tondi(p, a):
    (x1, y1), (x2, y2) = a["occhi"]
    r = a["raggio"] * 1.3
    for x, y in ((x1, y1), (x2, y2)):
        p.d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], outline=OUT, width=9 * SS)
    p.line([(x1 + r, y1), (x2 - r, y2)], w=8)


# ------------------------------------------------------------------ collo
def sciarpa(p, a):
    cx, y, w = a["collo"]
    p.rect([cx - w / 2, y - 26, cx + w / 2, y + 26], (230, 70, 80, 255), r=24)
    p.rect([cx + w * 0.2, y, cx + w * 0.38, y + 150], (230, 70, 80, 255), r=14)
    for k in range(3):
        p.line([(cx + w * 0.2 + 8 + k * 16, y + 150), (cx + w * 0.2 + 8 + k * 16, y + 175)], fill=(230, 70, 80, 255), w=6)
    for dx in (-0.3, 0, 0.3):
        p.line([(cx + dx * w, y - 24), (cx + dx * w, y + 24)], fill=(255, 255, 255, 255), w=8)


def papillon(p, a):
    cx, y, w = a["collo"]
    p.poly([(cx, y), (cx - 60, y - 35), (cx - 60, y + 35)], (200, 40, 70, 255))
    p.poly([(cx, y), (cx + 60, y - 35), (cx + 60, y + 35)], (200, 40, 70, 255))
    p.ell([cx - 16, y - 16, cx + 16, y + 16], (230, 70, 100, 255), lw=5)


def medaglia(p, a):
    cx, y, w = a.get("medaglia", a["collo"])
    p.poly([(cx - 40, y - 20), (cx - 10, y - 20), (cx + 10, y + 60), (cx - 20, y + 60)], (60, 120, 230, 255), lw=4)
    p.poly([(cx + 40, y - 20), (cx + 10, y - 20), (cx - 10, y + 60), (cx + 20, y + 60)], (230, 60, 70, 255), lw=4)
    p.ell([cx - 38, y + 50, cx + 38, y + 126], (255, 205, 50, 255))
    p.ell([cx - 20, y + 68, cx + 20, y + 108], (255, 225, 110, 255), lw=3)


ACCESSORI = {
    "nessuno": (None, "nessun accessorio"),
    "cappello_chef": (cappello_chef, "cucina, cibo, ricette"),
    "casco_astronauta": (casco_astronauta, "spazio, razzi, astronomia"),
    "cappello_paglia": (cappello_paglia, "estate, mare, vacanze, agricoltura"),
    "berretto_lana": (berretto_lana, "inverno, neve, freddo, montagna"),
    "cappello_natale": (cappello_natale, "Natale e feste di dicembre"),
    "tocco_laurea": (tocco_laurea, "scuola, universita', studio, cultura"),
    "cilindro": (cilindro, "eleganza, spettacolo, magia, cerimonie"),
    "corona": (corona, "premi, vincitori, record, re e regine"),
    "casco_cantiere": (casco_cantiere, "lavori, costruzioni, ingegneria, infrastrutture"),
    "cuffie": (cuffie, "musica, podcast, tecnologia, videogiochi"),
    "fascia_sport": (fascia_sport, "sport, allenamento, gare"),
    "occhiali_sole": (occhiali_sole, "sole, estate, cose 'cool'"),
    "occhiali_tondi": (occhiali_tondi, "scienza, studio, libri, scoperte"),
    "sciarpa": (sciarpa, "freddo, inverno, autunno"),
    "papillon": (papillon, "eleganza, feste, premiazioni"),
    "medaglia": (medaglia, "vittorie, sport, record"),
}
CAPPELLI = {"cappello_chef", "casco_astronauta", "cappello_paglia", "berretto_lana", "cappello_natale",
            "tocco_laurea", "cilindro", "corona", "casco_cantiere", "cuffie"}


def layer(nomi, w, h, anchors):
    """Restituisce un livello RGBA con gli accessori richiesti (lista di nomi)."""
    img = _c(w, h)
    p = P(img)
    for n in nomi or []:
        fn = ACCESSORI.get(n, (None,))[0]
        if fn:
            fn(p, anchors)
    return _down(img)
