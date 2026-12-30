"""Personaggi della serie "L'ultimo treno per Fondovalle", disegnati dal codice.

Ogni personaggio e' una marionetta snodata: gambe che camminano, braccia con
gomito, testa che si inclina, occhi che guardano, sopracciglia per le
espressioni e bocca che segue la voce. Si disegna con una "posa":

    posa = {"t": secondi, "cammina": fase o None, "verso": 1 o -1,
            "sguardo": (x, y), "ammicca": bool, "bocca": 0..1,
            "espr": "neutro" | "felice" | "preoccupato" | "sorpreso" |
                    "sospettoso" | "arrabbiato" | "spaventato",
            "braccia": "giu" | "fianchi" | "indica" | "saluta" | "alza" |
                       "pensa" | "tazza" | "mescola" | "libro" | "lanterna",
            "inclina": gradi, "scala": fattore, "seduto": bool}

Ogni funzione restituisce (immagine RGBA, (x, y) dei piedi nell'immagine).
"""
import math
from PIL import Image, ImageDraw

import stile

GOMMA = True      # stile "pupazzo di gomma"
GROSSO = 1.45     # braccia e gambe piu' paffute

SS = 2
INK = (14, 10, 22, 255)
LW = 7


class Pen:
    """Disegno vettoriale minimo con trasformazioni (rotazioni annidate)."""

    def __init__(self, w, h, ox, oy, k=1.0):
        self.k = k
        self.img = Image.new("RGBA", (int(w * k * SS), int(h * k * SS)), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        self.ox, self.oy = ox, oy
        self.m = [(1.0, 0.0, 0.0, 0.0, 1.0, 0.0)]

    # ---- trasformazioni
    def push(self, rot=0.0, px=0.0, py=0.0, dx=0.0, dy=0.0):
        """Ruota di rot gradi attorno a (px, py) e poi trasla di (dx, dy)."""
        a = math.radians(rot)
        c, s = math.cos(a), math.sin(a)
        # x' = c(x-px) - s(y-py) + px + dx
        n = (c, -s, px - c * px + s * py + dx, s, c, py - s * px - c * py + dy)
        a0, b0, c0, d0, e0, f0 = self.m[-1]
        a1, b1, c1, d1, e1, f1 = n
        self.m.append((a0 * a1 + b0 * d1, a0 * b1 + b0 * e1, a0 * c1 + b0 * f1 + c0,
                       d0 * a1 + e0 * d1, d0 * b1 + e0 * e1, d0 * c1 + e0 * f1 + f0))

    def pop(self):
        self.m.pop()

    def T(self, x, y):
        a, b, c, d, e, f = self.m[-1]
        X, Y = a * x + b * y + c, d * x + e * y + f
        return ((self.ox + X) * self.k * SS, (self.oy + Y) * self.k * SS)

    def w(self, v):
        return max(1, int(v * self.k * SS))

    # ---- forme
    def poly(self, pts, fill, lw=LW, outline=INK):
        P = [self.T(x, y) for x, y in pts]
        if fill is not None:
            self.d.polygon(P, fill=fill)
        if lw and outline is not None:
            self.d.line(P + [P[0], P[1]], fill=outline, width=self.w(lw), joint="curve")

    def line(self, pts, fill=INK, width=LW, caps=True):
        P = [self.T(x, y) for x, y in pts]
        self.d.line(P, fill=fill, width=self.w(width), joint="curve")
        if caps:
            r = self.w(width) / 2
            for x, y in (P[0], P[-1]):
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def ell(self, cx, cy, rx, ry, fill, lw=LW, outline=INK, a0=0, a1=360, n=48):
        pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + (0 if a1 - a0 >= 360 else 1))]
        self.poly(pts, fill, lw, outline)

    def dot(self, cx, cy, r, fill):
        x, y = self.T(cx, cy)
        R = r * self.k * SS
        self.d.ellipse([x - R, y - R, x + R, y + R], fill=fill)

    def arc(self, cx, cy, rx, ry, a0, a1, fill=INK, width=LW, n=24):
        pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
        self.line(pts, fill, width)

    def rrect(self, x0, y0, x1, y1, r, fill, lw=LW, outline=INK):
        pts = []
        for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
            for i in range(7):
                ang = math.radians(a + 15 * i)
                pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
        self.poly(pts, fill, lw, outline)

    def limb(self, pts, width, fill, lw=LW):
        self.line(pts, INK, width + 2 * lw)
        self.line(pts, fill, width)

    def done(self):
        im = self.img.resize((self.img.width // SS, self.img.height // SS), Image.LANCZOS)
        return im


# ------------------------------------------------------------------ pezzi comuni
EXPR = {
    #            brow_in, brow_out, brow_y, eye_scale, pupil, lid, smile
    "neutro":      (0, 0, 0, 1.0, 0.5, 0.0, 0.3),
    "felice":      (-4, 4, -4, 1.0, 0.5, 0.0, 1.0),
    "preoccupato": (-14, 6, -2, 1.05, 0.45, 0.0, -0.5),
    "sorpreso":    (-10, -10, -14, 1.18, 0.34, 0.0, 0.0),
    "sospettoso":  (8, -4, 4, 1.0, 0.5, 0.42, -0.2),
    "arrabbiato":  (14, -8, 2, 1.0, 0.5, 0.25, -0.7),
    "spaventato":  (-16, 4, -16, 1.22, 0.28, 0.0, -0.8),
}


def occhi(p, centri, rx, ry, posa, pelle, brow_w=1.0, ciglia=False, brow_col=INK, brow_th=9):
    e = EXPR.get(posa.get("espr", "neutro"), EXPR["neutro"])
    b_in, b_out, b_y, sc, pup, lid, _ = e
    lid = max(lid, posa.get("palpebre", 0))
    lx, ly = posa.get("sguardo", (0, 0))
    for i, (cx, cy) in enumerate(centri):
        side = -1 if i == 0 else 1
        Rx, Ry = rx * sc, ry * sc
        if posa.get("ammicca"):
            p.arc(cx, cy, Rx, Ry * 0.5, 15, 165, INK, 7)
        elif posa.get("espr") == "felice" and posa.get("felice_chiusi"):
            p.arc(cx, cy + Ry * 0.3, Rx, Ry * 0.7, 195, 345, INK, 8)
        else:
            p.ell(cx, cy, Rx, Ry, (255, 255, 255, 255), lw=6)
            pr = min(Rx, Ry) * pup * 1.25
            px = cx + lx * (Rx - pr) * 0.75
            py = cy + ly * (Ry - pr) * 0.75
            p.dot(px, py, pr, INK)
            p.dot(px + pr * 0.35, py - pr * 0.4, pr * 0.32, (255, 255, 255, 255))
            if lid > 0:
                top = cy - Ry
                yl = top + 2 * Ry * lid
                pts = [(cx + Rx * math.cos(math.radians(a)), cy + Ry * math.sin(math.radians(a))) for a in range(180, 361, 10)]
                pts = [(x, min(y, yl)) for x, y in pts]
                p.poly(pts, pelle, lw=0)
                p.line([(cx - Rx * 0.98, yl), (cx + Rx * 0.98, yl)], INK, 6)
            if ciglia:
                for kk in range(3):
                    a = math.radians(-150 + kk * 25) if side < 0 else math.radians(-30 - kk * 25)
                    x0, y0 = cx + Rx * math.cos(a), cy + Ry * math.sin(a)
                    p.line([(x0, y0), (x0 + 14 * math.cos(a), y0 + 14 * math.sin(a))], INK, 5)
        # sopracciglio
        by = cy - Ry - 14 + b_y
        bw = Rx * 1.05 * brow_w
        inner = cx - side * bw
        outer = cx + side * bw
        p.line([(inner, by + b_in), (cx, by + (b_in + b_out) / 2 - 3), (outer, by + b_out)], brow_col, brow_th)


def bocca(p, cx, cy, mw, posa, labbra=None):
    smile = EXPR.get(posa.get("espr", "neutro"), EXPR["neutro"])[6]
    smile = posa.get("sorriso", smile)
    o = max(0.0, min(1.0, posa.get("bocca", 0.0)))
    if posa.get("espr") in ("sorpreso", "spaventato") and o < 0.25:
        o = 0.25
    if o < 0.07:
        if smile >= 0:
            p.arc(cx, cy - mw * 0.2 * smile, mw / 2, mw * 0.3 * (0.3 + smile), 20, 160, labbra or INK, 7)
        else:
            p.arc(cx, cy + mw * 0.25, mw / 2, -mw * 0.25 * smile, 200, 340, labbra or INK, 7)
        return
    oh = mw * (0.2 + 0.55 * o)
    pts = []
    for i in range(25):
        a = math.radians(180 * i / 24)
        pts.append((cx + mw / 2 * math.cos(a), cy + oh * math.sin(a) * (0.9 + 0.3 * max(0, smile))))
    for i in range(1, 24):
        a = math.radians(180 * i / 24)
        pts.append((cx - mw / 2 * math.cos(a) * 0.98, cy - oh * 0.35 * math.sin(a) * (1 - max(0, smile))))
    p.poly(pts, (80, 20, 34, 255), lw=6, outline=labbra or INK)
    p.ell(cx, cy + oh * 0.75, mw * 0.24, oh * 0.28, (230, 92, 110, 255), lw=0)


def gamba(p, hx, hy, l1, l2, a, piega, col, scarpa, w=20, scarpa_w=34):
    """a: angolo della coscia (gradi, 0 = verticale, positivo in avanti)."""
    w, scarpa_w = w * GROSSO, scarpa_w * (1 + (GROSSO - 1) * 0.5)
    ar = math.radians(a)
    kx, ky = hx + l1 * math.sin(ar), hy + l1 * math.cos(ar)
    br = math.radians(a - piega)
    fx, fy = kx + l2 * math.sin(br), ky + l2 * math.cos(br)
    p.limb([(hx, hy), (kx, ky), (fx, fy)], w, col)
    p.ell(fx + scarpa_w * 0.35, fy - 2, scarpa_w, scarpa_w * 0.48, scarpa, lw=6)
    return fx, fy


def braccio(p, sx, sy, l1, l2, a, gomito, col, mano, w=18, r_mano=19):
    """a: angolo della spalla (0 = giu', positivo = in avanti/su)."""
    w, r_mano = w * GROSSO, r_mano * (1 + (GROSSO - 1) * 0.5)
    ar = math.radians(a)
    ex, ey = sx + l1 * math.sin(ar), sy + l1 * math.cos(ar)
    br = math.radians(a + gomito)
    hx, hy = ex + l2 * math.sin(br), ey + l2 * math.cos(br)
    p.limb([(sx, sy), (ex, ey), (hx, hy)], w, col)
    p.ell(hx, hy, r_mano, r_mano, mano, lw=6)
    return hx, hy


def passo(posa):
    """Restituisce (angolo gamba sx, dx, piega sx, dx, rimbalzo, oscillazione braccia)."""
    ph = posa.get("cammina")
    if ph is None:
        if posa.get("seduto"):
            return 75, 75, 85, 85, 0, 0
        return 0, 0, 0, 0, 0, 0
    s = math.sin(ph)
    a1, a2 = 30 * s, -30 * s
    k1 = 40 * max(0, math.sin(ph + math.pi / 2))
    k2 = 40 * max(0, math.sin(ph - math.pi / 2))
    bob = -7 * abs(math.cos(ph))
    return a1, a2, k1, k2, bob, -s


ARMS = {
    # (angolo verso l'esterno, piega del gomito) per braccio sinistro e destro.
    # 0 = braccio giu'; positivo = si apre verso l'esterno/l'alto; gomito negativo = avambraccio verso il corpo
    "giu": ((10, -12), (10, -12)),
    "fianchi": ((38, -125), (38, -125)),
    "indica": ((10, -12), (92, -4)),
    "saluta": ((10, -12), (145, 28)),
    "alza": ((150, 22), (150, 22)),
    "pensa": ((10, -12), (25, -150)),
    "punzona": ((22, -105), (22, -100)),
    "tazza": ((12, -14), (28, -110)),
    "mescola": ((14, -14), (40, -55)),
    "libro": ((30, -100), (30, -100)),
    "lanterna": ((10, -12), (128, 12)),
    "difesa": ((55, -115), (55, -115)),
    "biglietto": ((12, -14), (68, -30)),
}


def pose_braccia(posa, swing):
    nome = posa.get("braccia", "giu")
    (o1, e1), (o2, e2) = ARMS.get(nome, ARMS["giu"])
    t = posa.get("t", 0)
    if nome == "saluta":
        e2 += 22 * math.sin(t * 12)
    if nome == "mescola":
        o2 += 10 * math.sin(t * 5); e2 += 18 * math.cos(t * 5)
    if nome == "alza":
        o1 += 6 * math.sin(t * 9); o2 += 6 * math.sin(t * 9 + 1)
    o1 += 3 * math.sin(t * 1.7); o2 += 3 * math.sin(t * 1.9 + 1)
    # sinistro: rispecchiato; oscillazione della camminata nello stesso verso
    sw = 24 * swing if nome in ("giu",) else 0
    return (-o1 + sw, -e1), (o2 + sw, e2)


def _finish(p, posa, ox, oy):
    im = p.done()
    if GOMMA:
        im = stile.gomma(im, p.k)
    if posa.get("verso", 1) < 0:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
        ox = im.width / p.k - ox
    return im, (int(ox * p.k), int(oy * p.k))


def respiro(posa, f=2.0, amp=4):
    return amp * math.sin(posa.get("t", 0) * f)


# ------------------------------------------------------------------ TIC, il controllore
NAVY = (38, 54, 118, 255)
NAVY_L = (62, 82, 158, 255)
BRASS = (214, 166, 62, 255)
BRASS_L = (246, 208, 112, 255)
GLOVE = (250, 250, 248, 255)


def tic(posa):
    t = posa.get("t", 0)
    W_, H_, ox, oy = 420, 700, 210, 680
    p = Pen(W_, H_, ox, oy, posa.get("scala", 1.0))
    a1, a2, k1, k2, bob, swing = passo(posa)
    br = respiro(posa, 2.2, 3)
    p.push(dy=bob)
    # gambe
    for hx, a, k in () if posa.get("seduto") else ((-30, a2, k2), (30, a1, k1)):
        gamba(p, hx, -170, 88, 86, a, k, (30, 34, 60, 255), (20, 18, 26, 255), w=22)
    # braccio dietro
    (sa1, sg1), (sa2, sg2) = pose_braccia(posa, swing)
    braccio(p, -72, -300 + br, 72, 66, sa1, sg1, NAVY, GLOVE, w=26, r_mano=22)
    # giacca
    p.poly([(-78, -322 + br), (78, -322 + br), (92, -190), (100, -150), (30, -150), (0, -175), (-30, -150), (-100, -150), (-92, -190)], NAVY)
    p.poly([(-30, -320 + br), (30, -320 + br), (0, -255)], (250, 250, 250, 255), lw=5)
    p.poly([(-30, -320 + br), (0, -255), (-52, -300 + br)], NAVY_L, lw=5)
    p.poly([(30, -320 + br), (0, -255), (52, -300 + br)], NAVY_L, lw=5)
    p.poly([(-16, -318 + br), (0, -306 + br), (16, -318 + br), (16, -296 + br), (0, -306 + br), (-16, -296 + br)], (200, 40, 50, 255), lw=4)
    for y in (-245, -212, -180):
        p.ell(14, y, 8, 8, BRASS, lw=4)
    p.line([(-88, -196), (88, -196)], (24, 34, 80, 255), 6, caps=False)
    # catenella
    pts = [(14 - 50 * i / 10, -212 + 26 * math.sin(math.pi * i / 10)) for i in range(11)]
    for x, y in pts[::1]:
        p.ell(x, y, 5, 4, BRASS_L, lw=2)
    # testa = orologio
    tilt = posa.get("inclina", 0) + 2 * math.sin(t * 1.3)
    p.push(rot=tilt, px=0, py=-330)
    cy = -455 + br * 0.6
    R = 122
    p.rrect(-14, cy - R - 30, 14, cy - R + 4, 5, BRASS)
    p.ell(0, cy - R - 38, 20, 12, BRASS_L, lw=6)
    p.ell(0, cy, R, R, BRASS)
    p.ell(0, cy, R - 12, R - 12, BRASS_L, lw=0)
    p.ell(0, cy, R - 24, R - 24, (252, 246, 228, 255), lw=5)
    for i in range(12):
        a = math.radians(i * 30)
        r0 = R - 34 if i % 3 else R - 46
        p.line([(math.sin(a) * r0, cy - math.cos(a) * r0), (math.sin(a) * (R - 30), cy - math.cos(a) * (R - 30))], (90, 80, 70, 255), 4 if i % 3 else 6, caps=False)
    pelle = (252, 246, 228, 255)
    for x in (-62, 62):
        p.ell(x, cy + 40, 20, 12, (250, 196, 190, 255), lw=0)
    occhi(p, [(-38, cy - 32), (38, cy - 32)], 25, 30, posa, pelle)
    # baffi-lancetta: mostrano l'ora (o girano quando ha paura)
    h1, h2 = posa.get("lancette", (300, 60))
    if posa.get("espr") == "spaventato" or posa.get("gira"):
        h1 += t * 900; h2 += t * 1500
    elif posa.get("espr") in ("preoccupato", "sorpreso"):
        h1, h2 = 240 + 4 * math.sin(t * 20), 120 - 4 * math.sin(t * 20)
    for ang, ln, wd in ((h1, 70, 13), (h2, 82, 10)):
        a = math.radians(ang)
        bx, by = 0, cy + 22
        tx, ty = bx + math.sin(a) * ln, by - math.cos(a) * ln
        nx, ny = math.cos(a) * wd / 2, math.sin(a) * wd / 2
        p.poly([(bx - nx, by - ny), (tx - nx * 0.4, ty - ny * 0.4), (tx + math.sin(a) * 14, ty - math.cos(a) * 14), (tx + nx * 0.4, ty + ny * 0.4), (bx + nx, by + ny)], (30, 26, 34, 255), lw=3)
    p.ell(0, cy + 22, 9, 9, BRASS, lw=4)
    bocca(p, 0, cy + 58, 46, posa)
    # berretto
    p.push(rot=-6, px=0, py=cy - R)
    p.poly([(-92, cy - R + 26), (-80, cy - R - 40), (80, cy - R - 40), (92, cy - R + 26)], NAVY)
    p.ell(0, cy - R - 44, 84, 18, NAVY_L, lw=6)
    p.rrect(-92, cy - R + 2, 92, cy - R + 24, 6, BRASS, lw=5)
    p.ell(0, cy - R - 12, 20, 18, BRASS_L, lw=5)
    p.line([(-6, cy - R - 20), (6, cy - R - 20), (-2, cy - R - 2)], NAVY, 4, caps=False)
    p.poly([(-96, cy - R + 24), (96, cy - R + 24), (70, cy - R + 46), (-70, cy - R + 46)], (20, 22, 40, 255), lw=5)
    p.pop()
    p.pop()
    # braccio davanti (con punzonatrice)
    hx, hy = braccio(p, 72, -300 + br, 72, 66, sa2, sg2, NAVY, GLOVE, w=26, r_mano=22)
    if posa.get("punzonatrice", True):
        p.poly([(hx - 6, hy - 6), (hx + 38, hy - 30), (hx + 46, hy - 20), (hx + 4, hy + 6)], (170, 176, 188, 255), lw=5)
        p.poly([(hx - 2, hy + 4), (hx + 42, hy + 2), (hx + 42, hy + 14), (hx - 2, hy + 16)], (140, 146, 160, 255), lw=5)
    if posa.get("biglietto"):
        p.push(rot=-10, px=hx, py=hy)
        p.rrect(hx + 10, hy - 52, hx + 70, hy - 12, 4, (240, 226, 180, 255), lw=4)
        p.line([(hx + 20, hy - 40), (hx + 58, hy - 40)], (160, 60, 50, 255), 4)
        p.pop()
    p.pop()
    return _finish(p, posa, ox, oy)


# ------------------------------------------------------------------ FIAMMETTA, la lanterna clandestina
TIN = (46, 120, 92, 255)
TIN_D = (28, 78, 62, 255)
GLASS = (255, 222, 140, 255)


def fiammetta(posa):
    t = posa.get("t", 0)
    W_, H_, ox, oy = 380, 580, 190, 560
    p = Pen(W_, H_, ox, oy, posa.get("scala", 1.0))
    a1, a2, k1, k2, bob, swing = passo(posa)
    hop = posa.get("salto", 0)
    br = respiro(posa, 3.0, 3)
    p.push(dy=bob * 1.4 - hop)
    for hx, a, k in () if posa.get("seduto") else ((-22, a2, k2), (22, a1, k1)):
        gamba(p, hx, -86, 44, 42, a, k, (60, 50, 60, 255), (210, 50, 50, 255), w=16, scarpa_w=24)
    (sa1, sg1), (sa2, sg2) = pose_braccia(posa, swing)
    braccio(p, -62, -196 + br, 52, 46, sa1, sg1, TIN, (220, 60, 56, 255), w=15, r_mano=15)
    # sciarpa svolazzante dietro
    pts_t, pts_b = [], []
    for i in range(13):
        x = -50 - i * 13
        y = -286 + i * 5 + 9 * math.sin(t * 9 - i * 0.6) * (i / 12)
        pts_t.append((x, y - 11)); pts_b.append((x, y + 11))
    p.poly(pts_t + pts_b[::-1], (220, 52, 58, 255), lw=6)
    tilt = posa.get("inclina", 0) + 3 * math.sin(t * 1.6)
    p.push(rot=tilt, px=0, py=-100)
    # base
    p.poly([(-74, -128 + br), (74, -128 + br), (62, -86), (-62, -86)], TIN_D)
    # vetro (faccia)
    p.rrect(-70, -300 + br, 70, -124 + br, 14, GLASS)
    p.rrect(-56, -288 + br, -40, -140 + br, 6, (255, 240, 190, 255), lw=0)
    for x in (-70, 70):
        p.line([(x, -300 + br), (x, -124 + br)], TIN, 12, caps=False)
    p.line([(-72, -126 + br), (72, -126 + br)], TIN, 12)
    for x in (-62, 62):
        p.ell(x, -178 + br, 13, 8, (255, 160, 120, 255), lw=0)
    occhi(p, [(-28, -232 + br), (28, -232 + br)], 21, 25, posa, GLASS, ciglia=True, brow_th=7)
    bocca(p, 0, -172 + br, 38, posa)
    # cappello della lanterna
    p.poly([(-80, -296 + br), (80, -296 + br), (46, -336 + br), (-46, -336 + br)], TIN)
    p.poly([(-46, -336 + br), (46, -336 + br), (22, -352 + br), (-22, -352 + br)], TIN_D, lw=6)
    # sciarpa (nodo)
    p.rrect(-82, -302 + br, 82, -280 + br, 9, (230, 60, 64, 255), lw=6)
    # fiamma = ciuffo
    fl = 1 + 0.12 * math.sin(t * 17) + 0.08 * math.sin(t * 29)
    sw = 8 * math.sin(t * 6)
    p.poly([(-34, -348 + br), (-44, -390 + br), (-22 + sw * 0.4, -350 - 80 * fl + br), (-8 + sw * 0.7, -350 - 70 * fl + br), (sw, -350 - 125 * fl + br),
            (18 + sw * 0.5, -350 - 72 * fl + br), (30 + sw * 0.3, -350 - 88 * fl + br), (44, -388 + br), (34, -348 + br)], (255, 140, 36, 255), lw=6)
    p.poly([(-18, -352 + br), (-20, -384 + br), (sw * 0.6, -350 - 80 * fl + br), (20, -384 + br), (18, -352 + br)], (255, 232, 110, 255), lw=0)
    p.pop()
    braccio(p, 62, -196 + br, 52, 46, sa2, sg2, TIN, (220, 60, 56, 255), w=15, r_mano=15)
    p.pop()
    return _finish(p, posa, ox, oy)


# ------------------------------------------------------------------ SIGNOR OMBRELLO
def ombrello(posa):
    t = posa.get("t", 0)
    W_, H_, ox, oy = 360, 760, 180, 740
    p = Pen(W_, H_, ox, oy, posa.get("scala", 1.0))
    a1, a2, k1, k2, bob, swing = passo(posa)
    br = respiro(posa, 1.6, 3)
    seduto = posa.get("seduto")
    p.push(dy=bob)
    for hx, a, k in () if posa.get("seduto") else ((-18, a2, k2), (18, a1, k1)):
        gamba(p, hx, -150, 76, 74, a, k, (40, 40, 48, 255), (230, 230, 225, 255), w=14, scarpa_w=26)
    (sa1, sg1), (sa2, sg2) = pose_braccia(posa, swing)
    braccio(p, -54, -430 + br, 80, 70, sa1, sg1, (34, 36, 46, 255), GLOVE, w=14, r_mano=16)
    tilt = posa.get("inclina", 0) + 1.5 * math.sin(t * 1.1)
    p.push(rot=tilt, px=0, py=-160)
    black, sheen = (36, 38, 52, 255), (74, 86, 120, 255)
    body = []
    for i in range(21):
        y = -600 + 450 * i / 20
        s = i / 20
        wdt = 30 + 62 * math.sin(math.pi * min(1, s * 1.25 + 0.12)) * (1 - 0.4 * s)
        body.append((wdt, y + br * (1 - s)))
    pts = [(x, y) for x, y in body] + [(-x, y) for x, y in body[::-1]]
    p.poly(pts, black)
    for f in (-0.5, 0.05, 0.55):
        p.line([(x * f, y) for x, y in body[2:]], sheen, 5, caps=False)
    # cinturino
    p.rrect(-62, -300 + br * 0.4, 62, -282 + br * 0.4, 8, (60, 64, 84, 255), lw=5)
    p.ell(30, -291 + br * 0.4, 8, 8, (200, 200, 210, 255), lw=4)
    # faccia
    pelle = black
    occhi(p, [(-26, -500 + br), (28, -500 + br)], 18, 22, posa, pelle, brow_col=(200, 200, 210, 255), brow_th=6)
    p.ell(28, -500 + br, 26, 26, None, lw=6, outline=(222, 182, 80, 255))
    p.line([(54, -500 + br), (70, -440 + br), (60, -380 + br)], (222, 182, 80, 255), 3, caps=False)
    p.line([(-30, -462 + br), (-8, -470 + br), (0, -464 + br), (8, -470 + br), (30, -462 + br)], (220, 220, 228, 255), 7)
    m = dict(posa)
    bocca(p, 0, -440 + br, 32, m, labbra=(200, 200, 210, 255))
    # bombetta
    p.ell(0, -598 + br, 74, 14, (20, 20, 26, 255), lw=6)
    p.ell(0, -630 + br, 50, 40, (20, 20, 26, 255), lw=6, a0=180, a1=360)
    p.rrect(-50, -612 + br, 50, -600 + br, 3, (120, 40, 50, 255), lw=4)
    p.pop()
    braccio(p, 54, -430 + br, 80, 70, sa2, sg2, (34, 36, 46, 255), GLOVE, w=14, r_mano=16)
    # gocce che cadono
    if not posa.get("asciutto"):
        for i in range(4):
            ph = (t * 0.9 + i * 0.27) % 1
            x = (-46, 40, -20, 60)[i]
            y = -260 + ph * 260
            p.poly([(x, y - 12), (x + 6, y), (x, y + 6), (x - 6, y)], (140, 190, 255, int(255 * (1 - ph))), lw=0)
    p.pop()
    return _finish(p, posa, ox, oy)


# ------------------------------------------------------------------ CHEF MESTOLO
STEEL = (196, 202, 214, 255)
STEEL_L = (236, 240, 246, 255)


def mestolo(posa):
    t = posa.get("t", 0)
    W_, H_, ox, oy = 400, 760, 200, 740
    p = Pen(W_, H_, ox, oy, posa.get("scala", 1.0))
    a1, a2, k1, k2, bob, swing = passo(posa)
    br = respiro(posa, 2.4, 3)
    p.push(dy=bob)
    for hx, a, k in () if posa.get("seduto") else ((-26, a2, k2), (26, a1, k1)):
        gamba(p, hx, -160, 80, 78, a, k, (60, 60, 70, 255), (20, 20, 26, 255), w=22)
    (sa1, sg1), (sa2, sg2) = pose_braccia(posa, swing)
    braccio(p, -80, -322 + br, 74, 66, sa1, sg1, (245, 245, 240, 255), STEEL, w=26, r_mano=20)
    # giacca da cuoco
    p.poly([(-84, -330 + br), (84, -330 + br), (96, -150), (-96, -150)], (246, 246, 242, 255))
    for y in (-290, -250, -210):
        for x in (-22, 22):
            p.ell(x, y, 7, 7, (60, 60, 70, 255), lw=3)
    p.poly([(-40, -334 + br), (40, -334 + br), (24, -300 + br), (0, -312 + br), (-24, -300 + br)], (210, 44, 50, 255), lw=5)
    # grembiule
    p.poly([(-70, -230), (70, -230), (80, -140), (-80, -140)], (230, 226, 214, 255), lw=5)
    tilt = posa.get("inclina", 0) + 2 * math.sin(t * 1.5)
    p.push(rot=tilt, px=0, py=-330)
    cy = -445 + br
    # manico che fa da collo
    p.rrect(-12, cy + 70, 12, -320 + br, 5, STEEL)
    p.ell(0, cy, 100, 94, STEEL)
    p.ell(0, cy + 4, 84, 78, STEEL_L, lw=0)
    p.ell(-46, cy - 34, 18, 26, (255, 255, 255, 255), lw=0)
    occhi(p, [(-34, cy - 16), (34, cy - 16)], 22, 26, posa, STEEL_L, brow_th=12)
    # baffoni
    for s in (-1, 1):
        p.poly([(0, cy + 22), (s * 30, cy + 14), (s * 62, cy + 24), (s * 74, cy + 8), (s * 70, cy + 34), (s * 36, cy + 42)], (40, 30, 30, 255), lw=4)
    bocca(p, 0, cy + 52, 42, posa)
    # cappello da cuoco
    p.rrect(-64, cy - 112, 64, cy - 80, 8, (250, 250, 250, 255), lw=6)
    for x, y, r in ((-46, cy - 140, 34), (0, cy - 162, 42), (46, cy - 140, 34), (-20, cy - 130, 30), (24, cy - 128, 30)):
        p.ell(x, y, r, r, (252, 252, 252, 255), lw=6)
    # INDIZIO NASCOSTO della Notte 1: una formina da biscotti a stella infilata nel cappello
    if not posa.get("senza_formina"):
        fx_, fy_ = 50, cy - 100
        pts = []
        for i in range(10):
            ang = math.radians(-80 + 36 * i)
            rr = 26 if i % 2 == 0 else 11
            pts.append((fx_ + rr * math.cos(ang), fy_ + rr * math.sin(ang)))
        p.poly(pts, None, lw=9, outline=(170, 120, 40, 255))
        p.poly(pts, None, lw=4, outline=(255, 214, 90, 255))
    p.pop()
    hx, hy = braccio(p, 80, -322 + br, 74, 66, sa2, sg2, (245, 245, 240, 255), STEEL, w=26, r_mano=20)
    if posa.get("braccia") == "mescola":
        p.line([(hx, hy), (hx + 30, hy + 110)], (170, 120, 70, 255), 12)
    p.pop()
    return _finish(p, posa, ox, oy)


# ------------------------------------------------------------------ SIGNORA PIUMA
VELVET = (122, 70, 150, 255)
VELVET_L = (162, 110, 190, 255)


def piuma(posa):
    t = posa.get("t", 0)
    W_, H_, ox, oy = 420, 700, 210, 680
    p = Pen(W_, H_, ox, oy, posa.get("scala", 1.0))
    a1, a2, k1, k2, bob, swing = passo(posa)
    br = respiro(posa, 1.8, 3)
    p.push(dy=bob)
    for hx, a, k in () if posa.get("seduto") else ((-34, a2, k2), (34, a1, k1)):
        gamba(p, hx, -150, 70, 70, a, k, (240, 210, 200, 255), (150, 30, 70, 255), w=13, scarpa_w=22)
    (sa1, sg1), (sa2, sg2) = pose_braccia(posa, swing)
    braccio(p, -110, -290 + br, 66, 60, sa1, sg1, VELVET, (250, 240, 236, 255), w=16, r_mano=16)
    tilt = posa.get("inclina", 0) + 2 * math.sin(t * 1.2)
    p.push(rot=tilt, px=0, py=-160)
    cy = -310 + br
    # cuscino con angoli a sbuffo
    pts = []
    for i in range(64):
        a = 2 * math.pi * i / 64
        rx = 130 + 14 * math.cos(4 * a)
        ry = 140 + 14 * math.cos(4 * a)
        pts.append((rx * math.cos(a) * (1 + 0.05 * math.cos(2 * a)), cy + ry * math.sin(a)))
    p.poly(pts, VELVET)
    p.ell(-60, cy - 70, 34, 20, VELVET_L, lw=0)
    for x, y in ((-108, -112), (108, -112), (-108, 112), (108, 112)):
        p.ell(x * 1.08, cy + y * 1.08, 12, 12, (240, 190, 70, 255), lw=4)
        p.line([(x * 1.08, cy + y * 1.08 + 8), (x * 1.08 + (6 if x > 0 else -6), cy + y * 1.08 + 34)], (240, 190, 70, 255), 6)
    p.ell(0, cy + 6, 8, 8, (90, 46, 110, 255), lw=4)
    occhi(p, [(-44, cy - 30), (44, cy - 30)], 23, 27, posa, VELVET, ciglia=True, brow_col=(60, 30, 70, 255), brow_th=6)
    for x in (-82, 82):
        p.ell(x, cy + 20, 18, 10, (220, 120, 170, 255), lw=0)
    bocca(p, 0, cy + 44, 40, posa, labbra=(200, 30, 70, 255))
    # perle
    for i in range(11):
        a = math.radians(200 + i * 14)
        p.ell(110 * math.cos(a) * -1 * 0 + (-80 + i * 16), cy + 96 + 14 * math.sin(math.pi * i / 10), 8, 8, (250, 246, 236, 255), lw=3)
    # cappellino con piuma
    p.ell(30, cy - 136, 54, 16, (40, 26, 50, 255), lw=6)
    p.rrect(-8, cy - 176, 68, cy - 136, 10, (40, 26, 50, 255), lw=6)
    sway = 10 * math.sin(t * 2.3)
    fp = []
    for i in range(16):
        s = i / 15
        fp.append((40 + 120 * s + sway * s, cy - 170 - 150 * math.sin(s * 2.2) + 40 * s))
    left = [(x - 18 * math.sin(math.pi * i / 15), y - 16 * math.sin(math.pi * i / 15)) for i, (x, y) in enumerate(fp)]
    right = [(x + 14 * math.sin(math.pi * i / 15), y + 18 * math.sin(math.pi * i / 15)) for i, (x, y) in enumerate(fp)]
    p.poly(left + right[::-1], (255, 170, 200, 255), lw=5)
    p.line(fp, (200, 90, 140, 255), 4, caps=False)
    p.pop()
    hx, hy = braccio(p, 110, -290 + br, 66, 60, sa2, sg2, VELVET, (250, 240, 236, 255), w=16, r_mano=16)
    if posa.get("braccia") == "tazza":
        p.poly([(hx - 26, hy - 34), (hx + 26, hy - 34), (hx + 20, hy - 4), (hx - 20, hy - 4)], (255, 255, 255, 255), lw=5)
        p.arc(hx + 28, hy - 22, 10, 10, -90, 90, INK, 5)
        p.ell(hx, hy - 2, 34, 7, (255, 255, 255, 255), lw=5)
        for i in range(2):
            ph = (t * 0.6 + i * 0.5) % 1
            p.line([(hx - 8 + i * 14 + 6 * math.sin(t * 3 + i), hy - 44 - ph * 50), (hx - 8 + i * 14 + 6 * math.sin(t * 3 + i + 1), hy - 60 - ph * 50)], (255, 255, 255, int(180 * (1 - ph))), 5)
    p.pop()
    return _finish(p, posa, ox, oy)


# ------------------------------------------------------------------ PROFESSOR TOMO
LEATHER = (44, 98, 74, 255)
LEATHER_D = (28, 66, 50, 255)
GOLD = (226, 184, 82, 255)


def tomo(posa):
    t = posa.get("t", 0)
    W_, H_, ox, oy = 420, 720, 210, 700
    p = Pen(W_, H_, ox, oy, posa.get("scala", 1.0))
    a1, a2, k1, k2, bob, swing = passo(posa)
    br = respiro(posa, 1.5, 3)
    p.push(dy=bob)
    for hx, a, k in () if posa.get("seduto") else ((-40, a2, k2), (40, a1, k1)):
        gamba(p, hx, -150, 74, 72, a, k, (70, 60, 56, 255), (60, 36, 24, 255), w=18)
    (sa1, sg1), (sa2, sg2) = pose_braccia(posa, swing)
    braccio(p, -110, -330 + br, 70, 64, sa1, sg1, LEATHER_D, (246, 236, 216, 255), w=18, r_mano=17)
    tilt = posa.get("inclina", 0) + 1.5 * math.sin(t * 1.0)
    p.push(rot=tilt, px=0, py=-160)
    y0, y1 = -560 + br, -150
    # pagine sul lato
    p.poly([(104, y0 + 10), (128, y0 + 22), (128, y1 - 4), (104, y1 - 14)], (246, 236, 210, 255), lw=5)
    for i in range(1, 9):
        y = y0 + 20 + (y1 - y0 - 40) * i / 9
        p.line([(108, y), (124, y + 6)], (190, 176, 150, 255), 2, caps=False)
    # copertina
    p.rrect(-110, y0, 110, y1, 10, LEATHER)
    p.rrect(-112, y0, -80, y1, 8, LEATHER_D, lw=6)
    for y in (y0 + 40, y0 + 80, y1 - 80, y1 - 40):
        p.line([(-110, y), (-82, y)], GOLD, 6, caps=False)
    p.rrect(-66, y0 + 18, 96, y1 - 18, 6, None, lw=4, outline=GOLD)
    p.rrect(-40, y0 + 34, 70, y0 + 66, 4, GOLD, lw=4)
    for i in range(5):
        p.line([(-28 + i * 20, y0 + 50), (-18 + i * 20, y0 + 50)], LEATHER_D, 4, caps=False)
    # una stella d'oro sulla copertina (spenta: era troppo rivelatrice)
    if posa.get("stella"):
        sx, sy = 70, y1 - 60
        pts = []
        for i in range(10):
            ang = math.radians(-90 + 36 * i)
            rr = 22 if i % 2 == 0 else 9
            pts.append((sx + rr * math.cos(ang), sy + rr * math.sin(ang)))
        p.poly(pts, (255, 214, 90, 255), lw=4)
    # segnalibro
    sway = 6 * math.sin(t * 2)
    p.poly([(60, y0 - 4), (76, y0 - 4), (78 + sway, y0 - 50), (68 + sway, y0 - 40), (58 + sway, y0 - 50)], (200, 40, 50, 255), lw=4)
    cy = -410 + br
    occhi(p, [(-26, cy - 10), (52, cy - 10)], 22, 25, posa, LEATHER, brow_col=(246, 246, 240, 255), brow_th=12, brow_w=1.25)
    for x in (-26, 52):
        p.ell(x, cy - 10, 36, 36, None, lw=7, outline=GOLD)
    p.line([(-26 + 34, cy - 14), (52 - 34, cy - 14)], GOLD, 6)
    # barba bianca
    p.poly([(-46, cy + 30), (72, cy + 30), (64, cy + 90), (40, cy + 140), (13, cy + 120), (-14, cy + 140), (-38, cy + 90)], (246, 246, 240, 255), lw=6)
    bocca(p, 13, cy + 46, 36, posa)
    p.pop()
    hx, hy = braccio(p, 110, -330 + br, 70, 64, sa2, sg2, LEATHER_D, (246, 236, 216, 255), w=18, r_mano=17)
    # dita sporche d'inchiostro (indizio!)
    p.ell(hx + 8, hy + 8, 8, 7, (40, 60, 160, 255), lw=0)
    if posa.get("braccia") == "libro":
        p.push(rot=-8, px=hx, py=hy)
        p.poly([(hx - 70, hy - 50), (hx, hy - 40), (hx, hy + 10), (hx - 70, hy)], (246, 236, 210, 255), lw=5)
        p.poly([(hx, hy - 40), (hx + 70, hy - 50), (hx + 70, hy), (hx, hy + 10)], (246, 236, 210, 255), lw=5)
        for i in range(4):
            p.line([(hx - 60, hy - 34 + i * 9), (hx - 12, hy - 28 + i * 9)], (150, 140, 130, 255), 2, caps=False)
            p.line([(hx + 12, hy - 28 + i * 9), (hx + 60, hy - 34 + i * 9)], (150, 140, 130, 255), 2, caps=False)
        p.pop()
    p.pop()
    return _finish(p, posa, ox, oy)


# ------------------------------------------------------------------ BORTOLO, il baule
def bortolo(posa):
    t = posa.get("t", 0)
    W_, H_, ox, oy = 420, 340, 210, 320
    p = Pen(W_, H_, ox, oy, posa.get("scala", 1.0))
    lift = 6 + 4 * math.sin(t * 1.3) + posa.get("apri", 0)
    brown, brown_d = (128, 76, 44, 255), (92, 52, 30, 255)
    p.rrect(-170, -180, 170, 0, 14, brown)
    # interno buio con occhi
    p.poly([(-160, -182), (160, -182), (160, -182 + 2 - lift), (-160, -182 + 2 - lift)], (10, 8, 12, 255), lw=0)
    if lift > 7:
        lx = posa.get("sguardo", (0, 0))[0]
        for x in (-40, 40):
            if not posa.get("ammicca"):
                p.ell(x + lx * 10, -183 - lift * 0.45, 12, max(2, lift * 0.32), (255, 220, 90, 255), lw=0)
    p.push(rot=0, dy=-lift)
    p.rrect(-176, -250, 176, -178, 16, brown_d)
    p.pop()
    for x in (-110, 110):
        p.rrect(x - 14, -250 - lift, x + 14, 0, 4, (70, 44, 28, 255), lw=5)
    for x, y in ((-170, -176), (170, -176), (-170, 0), (170, 0)):
        p.ell(x, y, 18, 18, GOLD, lw=5)
    # lucchetto
    p.arc(0, -168, 18, 22, 180, 360, (180, 180, 190, 255), 8)
    p.rrect(-24, -168, 24, -120, 6, GOLD, lw=5)
    p.ell(0, -146, 6, 8, INK, lw=0)
    # etichette di viaggio
    p.push(rot=-12, px=-60, py=-70)
    p.rrect(-90, -100, -20, -50, 6, (240, 220, 160, 255), lw=4)
    p.pop()
    p.ell(60, -64, 34, 26, (120, 180, 220, 255), lw=4)
    p.ell(60, -64, 20, 14, None, lw=3, outline=(240, 240, 240, 255))
    return _finish(p, posa, ox, oy)


# ------------------------------------------------------------------ MAESTRO FONO', il grammofono
WOOD = (150, 90, 48, 255)
WOOD_D = (104, 60, 30, 255)


def fono(posa):
    t = posa.get("t", 0)
    W_, H_, ox, oy = 460, 760, 230, 740
    p = Pen(W_, H_, ox, oy, posa.get("scala", 1.0))
    a1, a2, k1, k2, bob, swing = passo(posa)
    br = respiro(posa, 2.0, 3)
    suona = posa.get("suona", True)
    p.push(dy=bob)
    for hx, a, k in () if posa.get("seduto") else ((-40, a2, k2), (40, a1, k1)):
        gamba(p, hx, -150, 64, 62, a, k, (60, 40, 30, 255), (30, 22, 20, 255), w=18)
    (sa1, sg1), (sa2, sg2) = pose_braccia(posa, swing)
    braccio(p, -110, -300 + br, 64, 58, sa1, sg1, WOOD_D, GLOVE, w=18, r_mano=17)
    tilt = posa.get("inclina", 0) + (4 * math.sin(t * 3.2) if suona else 1.5 * math.sin(t))
    p.push(rot=tilt, px=0, py=-160)
    # cassa di legno (faccia)
    p.rrect(-112, -380 + br, 112, -150, 14, WOOD)
    p.rrect(-96, -366 + br, 96, -166, 10, None, lw=4, outline=WOOD_D)
    for x in (-112, 112):
        p.ell(x, -380 + br, 10, 10, GOLD, lw=4)
    occhi(p, [(-38, -300 + br), (38, -300 + br)], 22, 26, posa, WOOD, brow_th=9)
    # baffi a manubrio
    for s_ in (-1, 1):
        p.line([(0, -250 + br), (s_ * 26, -256 + br), (s_ * 50, -250 + br), (s_ * 56, -266 + br)], (40, 26, 20, 255), 8)
    bocca(p, 0, -222 + br, 40, posa)
    # manovella che gira
    ca = t * 6 if suona else 0
    p.line([(112, -260 + br), (140, -260 + br)], (180, 180, 190, 255), 8)
    p.line([(140, -260 + br), (140 + 34 * math.cos(ca), -260 + br + 34 * math.sin(ca))], (180, 180, 190, 255), 8)
    p.ell(140 + 34 * math.cos(ca), -260 + br + 34 * math.sin(ca), 9, 9, (200, 40, 40, 255), lw=4)
    # piatto con il disco
    p.ell(0, -386 + br, 104, 18, (40, 30, 30, 255), lw=6)
    p.ell(0, -390 + br, 30, 6, (200, 40, 50, 255), lw=0)
    # tromba d'ottone (il "cappello")
    p.push(rot=-18 + 3 * math.sin(t * 2.5), px=40, py=-395 + br)
    p.poly([(28, -395 + br), (52, -395 + br), (60, -470 + br), (120, -600 + br), (-30, -650 + br), (20, -470 + br)], BRASS)
    p.ell(45, -625 + br, 78, 30, BRASS_L, lw=7)
    p.ell(45, -625 + br, 54, 18, (120, 80, 30, 255), lw=4)
    p.pop()
    if suona:
        for i in range(3):
            ph = (t * 0.7 + i / 3) % 1
            nx, ny = 120 + 120 * ph, -680 + br - 120 * ph + 20 * math.sin(t * 4 + i)
            p.ell(nx, ny, 12, 9, (250, 232, 190, int(255 * (1 - ph))), lw=0)
            p.line([(nx + 10, ny), (nx + 10, ny - 34)], (250, 232, 190, int(255 * (1 - ph))), 4, caps=False)
    p.pop()
    braccio(p, 110, -300 + br, 64, 58, sa2, sg2, WOOD_D, GLOVE, w=18, r_mano=17)
    p.pop()
    return _finish(p, posa, ox, oy)


# ------------------------------------------------------------------ ASTRONOMA LENTE, il cannocchiale
def lente(posa):
    t = posa.get("t", 0)
    W_, H_, ox, oy = 440, 800, 220, 780
    p = Pen(W_, H_, ox, oy, posa.get("scala", 1.0))
    br = respiro(posa, 1.7, 3)
    ph = posa.get("cammina")
    # treppiede (tre gambe che si alternano camminando)
    for i, base in enumerate((-70, 0, 70)):
        sw = 22 * math.sin((ph or 0) + i * 2.1) if ph is not None else 0
        p.line([(base * 0.3, -170), (base + sw, -4)], (120, 84, 50, 255), 18)
        p.line([(base * 0.3, -170), (base + sw, -4)], (160, 118, 70, 255), 10, caps=False)
        p.ell(base + sw, -4, 14, 8, INK, lw=0)
    (sa1, sg1), (sa2, sg2) = pose_braccia(posa, 0)
    purple = (70, 50, 130, 255)
    braccio(p, -64, -380 + br, 66, 60, sa1, sg1, purple, (250, 240, 236, 255), w=16, r_mano=16)
    tilt = posa.get("inclina", 0) + 2 * math.sin(t * 1.2)
    p.push(rot=tilt, px=0, py=-170)
    # mantella stellata
    p.poly([(-90, -170), (90, -170), (60, -420 + br), (-60, -420 + br)], purple)
    for x, y in ((-50, -220), (30, -260), (-20, -330), (50, -200), (0, -190)):
        p.poly([(x, y - 9), (x + 3, y - 3), (x + 9, y), (x + 3, y + 3), (x, y + 9), (x - 3, y + 3), (x - 9, y), (x - 3, y - 3)], (255, 230, 140, 255), lw=0)
    # tubo d'ottone (corpo e testa)
    p.rrect(-62, -640 + br, 62, -400 + br, 20, BRASS)
    for y in (-600, -470):
        p.rrect(-68, y + br, 68, y + 22 + br, 6, BRASS_L, lw=5)
    # obiettivo (in cima, come un cappello)
    p.rrect(-80, -700 + br, 80, -640 + br, 14, (60, 70, 100, 255))
    p.ell(0, -700 + br, 80, 16, (150, 210, 255, 255), lw=6)
    occhi(p, [(-26, -535 + br), (26, -535 + br)], 19, 23, posa, BRASS, ciglia=True, brow_th=6)
    # una lente da ingrandimento sull'occhio destro
    p.ell(26, -535 + br, 30, 30, None, lw=6, outline=(60, 70, 100, 255))
    bocca(p, 0, -488 + br, 32, posa, labbra=(160, 40, 80, 255))
    p.pop()
    braccio(p, 64, -380 + br, 66, 60, sa2, sg2, purple, (250, 240, 236, 255), w=16, r_mano=16)
    return _finish(p, posa, ox, oy)



# ------------------------------------------------------------------ NONNA CIABATTA
PINK = (236, 150, 170, 255)
PINK_L = (250, 196, 206, 255)
FUR = (252, 244, 236, 255)


def nonna(posa):
    """Una pantofola di pelo rosa con cuffia da notte, scialle e occhialini."""
    t = posa.get("t", 0)
    W_, H_, ox, oy = 420, 640, 210, 620
    p = Pen(W_, H_, ox, oy, posa.get("scala", 1.0))
    a1, a2, k1, k2, bob, swing = passo(posa)
    br = respiro(posa, 1.4, 4)
    p.push(dy=bob)
    for hx, a, k in () if posa.get("seduto") else ((-34, a2, k2), (34, a1, k1)):
        gamba(p, hx, -120, 56, 54, a, k, (250, 226, 214, 255), (120, 90, 160, 255), w=13, scarpa_w=22)
    (sa1, sg1), (sa2, sg2) = pose_braccia(posa, swing)
    braccio(p, -104, -250 + br, 60, 56, sa1, sg1, (150, 120, 200, 255), (250, 228, 216, 255), w=16, r_mano=15)
    tilt = posa.get("inclina", 0) + 2.5 * math.sin(t * 1.1)
    p.push(rot=tilt, px=0, py=-140)
    cy = -300 + br
    # suola e corpo della pantofola
    p.rrect(-118, cy - 150, 118, cy + 175, 100, PINK)
    p.rrect(-128, cy + 140, 128, cy + 190, 24, (200, 110, 130, 255), lw=6)
    # bordo di pelo sulla punta
    for i in range(9):
        x = -104 + i * 26
        p.ell(x, cy + 50 + 6 * math.sin(i * 1.3), 20, 18, FUR, lw=4)
    p.ell(-50, cy - 100, 30, 18, PINK_L, lw=0)
    occhi(p, [(-40, cy - 40), (40, cy - 40)], 20, 23, posa, PINK, brow_col=(240, 240, 240, 255), brow_th=7)
    for x in (-40, 40):
        p.ell(x, cy - 40, 30, 28, None, lw=5, outline=(190, 150, 70, 255))
    p.line([(-12, cy - 44), (12, cy - 44)], (190, 150, 70, 255), 5)
    for x in (-74, 74):
        p.ell(x, cy, 16, 10, (240, 110, 140, 255), lw=0)
    bocca(p, 0, cy + 10, 34, posa)
    # scialle viola
    p.poly([(-120, cy + 96), (120, cy + 96), (60, cy + 150), (0, cy + 176), (-60, cy + 150)], (150, 120, 200, 255), lw=6)
    for i in range(7):
        p.line([(-80 + i * 26, cy + 120), (-80 + i * 26, cy + 140)], (110, 86, 160, 255), 4, caps=False)
    # cuffia da notte con pompon
    p.poly([(-120, cy - 120), (-70, cy - 190), (0, cy - 214), (70, cy - 190), (120, cy - 120), (60, cy - 140), (0, cy - 146), (-60, cy - 140)], (250, 250, 236, 255), lw=6)
    sway = 6 * math.sin(t * 1.8)
    p.line([(70, cy - 190), (120 + sway, cy - 220), (150 + sway, cy - 180)], (250, 250, 236, 255), 18)
    p.ell(156 + sway, cy - 172, 22, 22, (150, 120, 200, 255), lw=5)
    for x in range(-100, 110, 40):
        p.dot(x, cy - 150, 5, (150, 120, 200, 255))
    p.pop()
    braccio(p, 104, -250 + br, 60, 56, sa2, sg2, (150, 120, 200, 255), (250, 228, 216, 255), w=16, r_mano=15)
    p.pop()
    return _finish(p, posa, ox, oy)


# ------------------------------------------------------------------ DOTTOR TERMOS
TARTAN = (180, 40, 46, 255)
STEEL = (180, 190, 204, 255)


def termos(posa):
    """Un thermos scozzese con il tappo-tazza come cappello, specchietto da dottore e stetoscopio."""
    t = posa.get("t", 0)
    W_, H_, ox, oy = 420, 760, 210, 740
    p = Pen(W_, H_, ox, oy, posa.get("scala", 1.0))
    a1, a2, k1, k2, bob, swing = passo(posa)
    trema = posa.get("trema", 1.0) * 2.2 * math.sin(t * 31)
    br = respiro(posa, 2.6, 3)
    p.push(dy=bob, dx=trema)
    for hx, a, k in () if posa.get("seduto") else ((-36, a2, k2), (36, a1, k1)):
        gamba(p, hx, -150, 74, 72, a, k, (50, 54, 70, 255), (30, 30, 36, 255), w=17)
    (sa1, sg1), (sa2, sg2) = pose_braccia(posa, swing)
    braccio(p, -92, -390 + br, 70, 64, sa1, sg1, (250, 250, 250, 255), (250, 230, 214, 255), w=18, r_mano=17)
    tilt = posa.get("inclina", 0) + 1.5 * math.sin(t * 1.3)
    p.push(rot=tilt, px=0, py=-170)
    y0, y1 = -600 + br, -150
    # corpo d'acciaio con fascia scozzese
    p.rrect(-92, y0, 92, y1, 40, STEEL)
    p.rrect(-92, y0 + 190, 92, y1 - 40, 6, TARTAN, lw=6)
    for x in range(-80, 92, 34):
        p.line([(x, y0 + 196), (x, y1 - 46)], (120, 20, 30, 255), 5, caps=False)
    for y in range(int(y0 + 210), int(y1 - 50), 34):
        p.line([(-88, y), (88, y)], (230, 190, 70, 255), 3, caps=False)
    p.line([(-70, y0 + 30), (-70, y0 + 170)], (230, 236, 246, 255), 10)
    # camice bianco aperto
    p.poly([(-96, y0 + 170), (-40, y0 + 186), (-60, y1 + 4), (-100, y1 + 4)], (250, 250, 250, 255), lw=6)
    p.poly([(96, y0 + 170), (40, y0 + 186), (60, y1 + 4), (100, y1 + 4)], (250, 250, 250, 255), lw=6)
    cy = y0 + 92
    occhi(p, [(-34, cy), (34, cy)], 21, 25, posa, STEEL, brow_col=(60, 60, 70, 255), brow_th=7)
    bocca(p, 0, cy + 50, 34, posa)
    for x in (-62, 62):
        p.ell(x, cy + 30, 12, 8, (240, 150, 160, 255), lw=0)
    # baffetti
    p.line([(-26, cy + 34), (0, cy + 28), (26, cy + 34)], (60, 60, 70, 255), 8)
    # stetoscopio
    p.line([(-40, y0 + 186), (-30, y0 + 250), (0, y0 + 270), (30, y0 + 250), (40, y0 + 186)], (40, 40, 50, 255), 7, caps=False)
    p.ell(0, y0 + 280, 14, 14, STEEL, lw=5)
    # specchietto frontale
    p.line([(-92, y0 + 26), (92, y0 + 26)], (60, 60, 70, 255), 8, caps=False)
    p.ell(0, y0 + 20, 26, 26, (236, 244, 252, 255), lw=6)
    p.ell(-6, y0 + 14, 8, 8, (255, 255, 255, 255), lw=0)
    # tappo-tazza come cappello
    p.rrect(-74, y0 - 70, 74, y0 - 4, 14, TARTAN, lw=6)
    p.rrect(-80, y0 - 10, 80, y0 + 6, 6, (120, 20, 30, 255), lw=5)
    p.pop()
    hx, hy = braccio(p, 92, -390 + br, 70, 64, sa2, sg2, (250, 250, 250, 255), (250, 230, 214, 255), w=18, r_mano=17)
    if posa.get("braccia") == "tazza":
        p.poly([(hx - 26, hy - 34), (hx + 26, hy - 34), (hx + 20, hy - 4), (hx - 20, hy - 4)], TARTAN, lw=5)
        p.ell(hx, hy - 34, 26, 6, (170, 120, 60, 255), lw=4)
        for i in range(2):
            ph = (t * 0.6 + i * 0.5) % 1
            p.line([(hx - 8 + i * 14 + 6 * math.sin(t * 3 + i), hy - 44 - ph * 50), (hx - 8 + i * 14 + 6 * math.sin(t * 3 + i + 1), hy - 60 - ph * 50)], (255, 255, 255, int(180 * (1 - ph))), 5)
    p.pop()
    return _finish(p, posa, ox, oy)



# ------------------------------------------------------------------ MASTRO GOMMA, il bibliotecario
ROSA_G = (240, 140, 150, 255)
BLU_G = (90, 140, 210, 255)


def gomma(posa):
    """Una gomma da cancellare rosa e blu, con occhialini a mezzaluna e una matita dietro l'orecchio."""
    t = posa.get("t", 0)
    W_, H_, ox, oy = 420, 720, 210, 700
    p = Pen(W_, H_, ox, oy, posa.get("scala", 1.0))
    a1, a2, k1, k2, bob, swing = passo(posa)
    br = respiro(posa, 2.0, 3)
    p.push(dy=bob)
    for hx, a, k in () if posa.get("seduto") else ((-36, a2, k2), (36, a1, k1)):
        gamba(p, hx, -150, 70, 68, a, k, (60, 56, 80, 255), (40, 30, 30, 255), w=16)
    (sa1, sg1), (sa2, sg2) = pose_braccia(posa, swing)
    braccio(p, -100, -330 + br, 66, 60, sa1, sg1, (70, 70, 110, 255), (250, 230, 214, 255), w=17, r_mano=16)
    tilt = posa.get("inclina", 0) + 1.5 * math.sin(t * 1.2)
    p.push(rot=tilt, px=0, py=-160)
    y0, y1 = -540 + br, -150
    # meta' rosa (testa) e meta' blu (corpo), angoli consumati
    p.rrect(-100, y0, 100, y1, 46, BLU_G)
    p.rrect(-100, y0, 100, y0 + 220, 46, ROSA_G)
    p.line([(-100, y0 + 214), (100, y0 + 214)], INK, 6, caps=False)
    p.ell(-50, y0 + 40, 26, 14, (250, 190, 196, 255), lw=0)
    # briciole di gomma
    for i in range(3):
        ph = (t * 0.4 + i * 0.33) % 1
        p.ell(-70 + i * 60, y1 + 20 + ph * 40, 6, 4, (240, 170, 176, int(255 * (1 - ph))), lw=0)
    cy = y0 + 110
    occhi(p, [(-36, cy), (36, cy)], 20, 23, posa, ROSA_G, brow_col=(80, 60, 70, 255), brow_th=7)
    for x in (-36, 36):
        p.arc(x, cy + 2, 30, 26, 0, 180, (190, 150, 70, 255), 5)
    p.line([(-8, cy + 6), (8, cy + 6)], (190, 150, 70, 255), 5)
    bocca(p, 0, cy + 58, 34, posa)
    # scritta sulla fascia blu
    p.rrect(-70, y0 + 250, 70, y0 + 300, 10, (240, 240, 250, 255), lw=5)
    for i in range(4):
        p.line([(-50 + i * 30, y0 + 275), (-34 + i * 30, y0 + 275)], BLU_G, 5, caps=False)
    # matita dietro "l'orecchio"
    p.push(rot=-30, px=100, py=y0 + 30)
    p.rrect(90, y0 - 40, 116, y0 + 90, 4, (250, 200, 70, 255), lw=5)
    p.poly([(90, y0 + 90), (116, y0 + 90), (103, y0 + 122)], (240, 210, 170, 255), lw=5)
    p.pop()
    p.pop()
    braccio(p, 100, -330 + br, 66, 60, sa2, sg2, (70, 70, 110, 255), (250, 230, 214, 255), w=17, r_mano=16)
    p.pop()
    return _finish(p, posa, ox, oy)



# ------------------------------------------------------------------ ROSMARINA, la giardiniera
VERDE_R = (90, 150, 110, 255)
VERDE_RL = (140, 196, 150, 255)


def rosmarina(posa):
    """Un annaffiatoio verde con il beccuccio come naso, cappello di paglia con un fiore e grembiule."""
    t = posa.get("t", 0)
    W_, H_, ox, oy = 460, 720, 230, 700
    p = Pen(W_, H_, ox, oy, posa.get("scala", 1.0))
    a1, a2, k1, k2, bob, swing = passo(posa)
    br = respiro(posa, 1.9, 3)
    p.push(dy=bob)
    for hx, a, k in () if posa.get("seduto") else ((-40, a2, k2), (40, a1, k1)):
        gamba(p, hx, -150, 70, 68, a, k, (120, 90, 60, 255), (60, 90, 50, 255), w=16, scarpa_w=30)
    (sa1, sg1), (sa2, sg2) = pose_braccia(posa, swing)
    braccio(p, -112, -320 + br, 64, 60, sa1, sg1, VERDE_R, (250, 226, 200, 255), w=17, r_mano=16)
    tilt = posa.get("inclina", 0) + 2 * math.sin(t * 1.3)
    p.push(rot=tilt, px=0, py=-160)
    y0, y1 = -500 + br, -150
    # manico ad arco dietro
    p.arc(0, y0 + 10, 90, 70, 180, 360, INK, 30)
    p.arc(0, y0 + 10, 90, 70, 180, 360, VERDE_RL, 16)
    # corpo
    p.rrect(-112, y0, 112, y1, 50, VERDE_R)
    p.ell(-60, y0 + 50, 28, 16, VERDE_RL, lw=0)
    for i in range(4):
        p.line([(-112, y0 + 60 + i * 80), (112, y0 + 60 + i * 80)], (70, 120, 86, 255), 4, caps=False)
    cy = y0 + 110
    occhi(p, [(-40, cy), (40, cy)], 21, 24, posa, VERDE_R, ciglia=True, brow_col=(60, 70, 40, 255), brow_th=6)
    for x in (-74, 74):
        p.ell(x, cy + 36, 14, 9, (240, 140, 140, 255), lw=0)
    # beccuccio-naso con la rosetta
    p.poly([(90, cy + 40), (190, cy - 30), (204, cy - 14), (100, cy + 70)], VERDE_RL, lw=6)
    p.ell(204, cy - 24, 20, 26, (200, 170, 90, 255), lw=5)
    for k in range(5):
        p.dot(200 + (k % 2) * 8, cy - 36 + k * 6, 3, INK)
    bocca(p, -6, cy + 60, 34, posa)
    # grembiule
    p.poly([(-80, cy + 110), (80, cy + 110), (90, y1 - 10), (-90, y1 - 10)], (250, 236, 200, 255), lw=6)
    p.rrect(-40, cy + 150, 40, cy + 200, 10, (240, 210, 160, 255), lw=4)
    # cappello di paglia con fiore
    p.ell(0, y0 - 6, 150, 30, (236, 200, 110, 255), lw=6)
    p.rrect(-80, y0 - 70, 80, y0 - 4, 30, (236, 200, 110, 255), lw=6)
    p.rrect(-80, y0 - 30, 80, y0 - 10, 6, (200, 60, 70, 255), lw=4)
    sway = 4 * math.sin(t * 2)
    for k in range(5):
        a = math.radians(k * 72 + 20 * math.sin(t))
        p.ell(70 + sway + 18 * math.cos(a), y0 - 50 + 18 * math.sin(a), 14, 14, (250, 120, 150, 255), lw=4)
    p.ell(70 + sway, y0 - 50, 10, 10, (250, 220, 90, 255), lw=4)
    p.pop()
    braccio(p, 112, -320 + br, 64, 60, sa2, sg2, VERDE_R, (250, 226, 200, 255), w=17, r_mano=16)
    p.pop()
    return _finish(p, posa, ox, oy)


# ------------------------------------------------------------------ BUSSOLA, il navigatore
OTTONE_B = (214, 170, 80, 255)
OTTONE_BL = (240, 206, 120, 255)


def bussola(posa):
    """Una bussola d'ottone rotonda con il vetro, l'ago rosso e blu sopra gli occhi, berretto da marinaio e baffoni."""
    t = posa.get("t", 0)
    W_, H_, ox, oy = 460, 720, 230, 700
    p = Pen(W_, H_, ox, oy, posa.get("scala", 1.0))
    a1, a2, k1, k2, bob, swing = passo(posa)
    br = respiro(posa, 2.1, 3)
    p.push(dy=bob)
    for hx, a, k in () if posa.get("seduto") else ((-38, a2, k2), (38, a1, k1)):
        gamba(p, hx, -150, 70, 68, a, k, (40, 50, 90, 255), (40, 30, 30, 255), w=16)
    (sa1, sg1), (sa2, sg2) = pose_braccia(posa, swing)
    braccio(p, -118, -300 + br, 64, 60, sa1, sg1, (40, 50, 90, 255), (250, 250, 250, 255), w=17, r_mano=16)
    tilt = posa.get("inclina", 0) + 2 * math.sin(t * 1.4)
    p.push(rot=tilt, px=0, py=-160)
    cy0 = -330 + br
    R = 130
    # anello per appenderla
    p.ell(0, cy0 - R - 18, 26, 26, (0, 0, 0, 0), lw=10)
    p.rrect(-22, cy0 - R - 14, 22, cy0 - R + 12, 6, OTTONE_B, lw=5)
    # cassa d'ottone e vetro
    p.ell(0, cy0, R + 14, R + 14, OTTONE_B, lw=7)
    p.ell(0, cy0, R - 8, R - 8, (200, 232, 226, 255), lw=5)
    # rosa dei venti sullo sfondo del quadrante
    for k in range(8):
        a_ = math.radians(k * 45)
        l = R - 22 if k % 2 == 0 else R - 60
        c_ = (150, 196, 190, 255) if k % 2 == 0 else (170, 210, 204, 255)
        q = math.radians(k * 45 + 90)
        p.poly([(14 * math.cos(q), cy0 + 14 * math.sin(q)), (l * math.cos(a_), cy0 + l * math.sin(a_)),
                (-14 * math.cos(q), cy0 - 14 * math.sin(q))], c_, lw=0)
    p.ell(-50, cy0 - 60, 34, 16, (255, 255, 255, 180), lw=0)
    # ago: oscilla piano, impazzisce quando ha paura
    if posa.get("espr") == "spaventato":
        ang = t * 900
    else:
        ang = 12 * math.sin(t * 1.7)
    a = math.radians(ang - 90)
    nx, ny = math.cos(a), math.sin(a)
    px_, py_ = -ny, nx
    tipN = (0 + nx * 100, cy0 - 70 + ny * 100 * 0.4)
    base = (0, cy0 - 70)
    p.poly([(base[0] + px_ * 12, base[1] + py_ * 5), tipN, (base[0] - px_ * 12, base[1] - py_ * 5)], (220, 50, 50, 255), lw=4)
    tipS = (0 - nx * 100, cy0 - 70 - ny * 100 * 0.4)
    p.poly([(base[0] + px_ * 12, base[1] + py_ * 5), tipS, (base[0] - px_ * 12, base[1] - py_ * 5)], (60, 90, 200, 255), lw=4)
    p.dot(base[0], base[1], 9, OTTONE_B)
    # faccia
    cy = cy0 + 10
    occhi(p, [(-42, cy), (42, cy)], 22, 25, posa, (246, 240, 222, 255), brow_col=(90, 70, 40, 255), brow_th=7)
    bocca(p, 0, cy + 72, 34, posa)
    # baffoni
    for sx in (-1, 1):
        p.poly([(0, cy + 44), (sx * 70, cy + 36), (sx * 96, cy + 20), (sx * 80, cy + 52), (sx * 20, cy + 58)], (120, 90, 60, 255), lw=4)
    # berretto bianco da marinaio con la fascia blu
    p.ell(0, cy0 - R - 10, 110, 22, (250, 250, 250, 255), lw=6)
    p.rrect(-80, cy0 - R - 70, 80, cy0 - R - 8, 30, (250, 250, 250, 255), lw=6)
    p.rrect(-82, cy0 - R - 30, 82, cy0 - R - 10, 6, (40, 70, 150, 255), lw=4)
    p.ell(0, cy0 - R - 74, 14, 10, (220, 50, 50, 255), lw=4)
    p.pop()
    braccio(p, 118, -300 + br, 64, 60, sa2, sg2, (40, 50, 90, 255), (250, 250, 250, 255), w=17, r_mano=16)
    p.pop()
    return _finish(p, posa, ox, oy)


# ------------------------------------------------------------------ POSTINO TIMBRO
LEGNO_T = (176, 116, 64, 255)
LEGNO_TL = (214, 156, 96, 255)


def timbro(posa):
    """Un timbro postale: pomello di legno come testa, manico, base di gomma rossa, berretto e borsa da postino."""
    t = posa.get("t", 0)
    W_, H_, ox, oy = 460, 740, 230, 720
    p = Pen(W_, H_, ox, oy, posa.get("scala", 1.0))
    a1, a2, k1, k2, bob, swing = passo(posa)
    br = respiro(posa, 2.4, 3)
    p.push(dy=bob)
    for hx, a, k in () if posa.get("seduto") else ((-40, a2, k2), (40, a1, k1)):
        gamba(p, hx, -150, 70, 68, a, k, (40, 60, 110, 255), (40, 30, 30, 255), w=16)
    (sa1, sg1), (sa2, sg2) = pose_braccia(posa, swing)
    braccio(p, -100, -330 + br, 64, 60, sa1, sg1, (40, 60, 110, 255), (250, 230, 214, 255), w=17, r_mano=16)
    tilt = posa.get("inclina", 0) + 2.5 * math.sin(t * 2.0)
    p.push(rot=tilt, px=0, py=-160)
    # base di gomma rossa con le lettere a rovescio
    p.rrect(-120, -230 + br, 120, -150, 14, (200, 50, 50, 255))
    for i in range(5):
        p.rrect(-90 + i * 38, -205 + br, -70 + i * 38, -170, 4, (150, 30, 30, 255), lw=0)
    p.rrect(-110, -260 + br, 110, -224 + br, 10, (90, 60, 40, 255))
    # manico-corpo di legno
    y0 = -560 + br
    p.rrect(-80, y0 + 150, 80, -256 + br, 30, LEGNO_T)
    p.line([(-40, y0 + 170), (-40, -270 + br)], LEGNO_TL, 8, caps=False)
    # borsa a tracolla
    p.line([(-80, y0 + 160), (70, -300 + br)], (110, 70, 40, 255), 12)
    p.rrect(30, -330 + br, 120, -260 + br, 12, (150, 100, 50, 255), lw=5)
    p.rrect(52, -318 + br, 98, -300 + br, 4, (250, 240, 220, 255), lw=3)
    # pomello-testa
    cy = y0 + 70
    p.ell(0, cy, 112, 104, LEGNO_TL)
    p.ell(-46, cy - 50, 30, 16, (240, 200, 150, 255), lw=0)
    occhi(p, [(-38, cy - 4), (38, cy - 4)], 21, 24, posa, LEGNO_TL, brow_col=(90, 50, 30, 255), brow_th=7)
    for x in (-70, 70):
        p.ell(x, cy + 34, 14, 9, (240, 140, 120, 255), lw=0)
    bocca(p, 0, cy + 52, 32, posa)
    # berretto da postino con la busta
    p.rrect(-92, cy - 150, 92, cy - 82, 22, (40, 60, 110, 255), lw=6)
    p.rrect(-104, cy - 92, 70, cy - 74, 8, (20, 30, 60, 255), lw=5)
    p.rrect(-24, cy - 136, 24, cy - 104, 4, (250, 240, 220, 255), lw=4)
    p.line([(-24, cy - 136), (0, cy - 118), (24, cy - 136)], INK, 3, caps=False)
    p.pop()
    braccio(p, 100, -330 + br, 64, 60, sa2, sg2, (40, 60, 110, 255), (250, 230, 214, 255), w=17, r_mano=16)
    p.pop()
    return _finish(p, posa, ox, oy)


# ------------------------------------------------------------------ CAPORALE CARICA, il soldatino a molla
ROSSO_C = (200, 50, 50, 255)
LATTA_C = (236, 214, 190, 255)


def carica(posa):
    """Un soldatino di latta a molla: colbacco con il pennacchio, giubba rossa, guance tonde e la chiave nella schiena."""
    t = posa.get("t", 0)
    W_, H_, ox, oy = 480, 800, 240, 780
    p = Pen(W_, H_, ox, oy, posa.get("scala", 1.0))
    a1, a2, k1, k2, bob, swing = passo(posa)
    br = respiro(posa, 2.2, 2)
    scarico = posa.get("espr") == "spaventato"
    p.push(dy=bob)
    for hx, a, k in () if posa.get("seduto") else ((-36, a2, k2), (36, a1, k1)):
        gamba(p, hx, -150, 70, 68, a, k, (40, 40, 60, 255), (20, 20, 30, 255), w=17)
    (sa1, sg1), (sa2, sg2) = pose_braccia(posa, swing)
    braccio(p, -96, -330 + br, 64, 60, sa1, sg1, ROSSO_C, (250, 250, 250, 255), w=17, r_mano=16)
    tilt = posa.get("inclina", 0) + (6 * math.sin(t * 0.8) if scarico else 1.2 * math.sin(t * 3))
    p.push(rot=tilt, px=0, py=-160)
    # chiave a molla dietro (gira piano, quasi ferma quando si scarica)
    ang = t * (40 if scarico else 220)
    kx, ky = -120, -300 + br
    p.line([(kx + 40, ky), (kx, ky)], (180, 150, 80, 255), 14)
    for sgn in (1, -1):
        a = math.radians(ang + (0 if sgn > 0 else 180))
        p.ell(kx - 10 + 34 * math.cos(a) * 0.35, ky + 34 * math.sin(a), 22, 30, (214, 180, 90, 255), lw=5)
    # corpo: giubba rossa con le bandoliere bianche
    y0 = -540 + br
    p.rrect(-96, y0 + 170, 96, -150, 30, ROSSO_C)
    p.line([(-90, y0 + 190), (80, -170)], (250, 250, 250, 255), 14)
    p.line([(90, y0 + 190), (-80, -170)], (250, 250, 250, 255), 14)
    p.rrect(-96, -200, 96, -160, 10, (30, 30, 50, 255), lw=5)
    p.rrect(-20, -196, 20, -164, 4, (230, 190, 80, 255), lw=4)
    for i in range(3):
        p.dot(0, y0 + 210 + i * 40, 7, (230, 190, 80, 255))
    # testa di latta con le guance dipinte
    cy = y0 + 80
    p.rrect(-80, cy - 70, 80, cy + 90, 40, LATTA_C)
    for x in (-50, 50):
        p.ell(x, cy + 40, 18, 14, (240, 110, 110, 255), lw=0)
    if scarico:
        posa = dict(posa, palpebre=0.5)
    occhi(p, [(-32, cy + 2), (32, cy + 2)], 18, 21, posa, LATTA_C, brow_col=(60, 40, 30, 255), brow_th=7)
    bocca(p, 0, cy + 58, 28, posa)
    p.line([(-30, cy + 30), (30, cy + 30)], (120, 80, 60, 255), 6)
    # colbacco nero con il pennacchio
    p.rrect(-78, cy - 200, 78, cy - 60, 30, (30, 26, 40, 255))
    p.rrect(-82, cy - 80, 82, cy - 58, 6, (230, 190, 80, 255), lw=4)
    p.line([(-70, cy - 56), (-60, cy + 30)], (230, 190, 80, 255), 5)
    p.line([(70, cy - 56), (60, cy + 30)], (230, 190, 80, 255), 5)
    sway = 6 * math.sin(t * 2)
    p.ell(30 + sway, cy - 220, 18, 36, (250, 250, 250, 255), lw=5)
    p.ell(30 + sway, cy - 186, 12, 10, ROSSO_C, lw=4)
    p.pop()
    braccio(p, 96, -330 + br, 64, 60, sa2, sg2, ROSSO_C, (250, 250, 250, 255), w=17, r_mano=16)
    p.pop()
    return _finish(p, posa, ox, oy)


PERSONAGGI = {"TIC": tic, "FIAMMETTA": fiammetta, "OMBRELLO": ombrello, "MESTOLO": mestolo,
              "PIUMA": piuma, "TOMO": tomo, "BORTOLO": bortolo, "FONO": fono, "LENTE": lente,
              "NONNA": nonna, "TERMOS": termos, "GOMMA": gomma, "ROSMARINA": rosmarina, "BUSSOLA": bussola, "TIMBRO": timbro, "CARICA": carica,
              "MACCHINISTA": macchinista}


# ------------------------------------------------------------------ IL MACCHINISTA, la caldaia col berretto a righe
FERRO_M = (54, 92, 74, 255)
FERRO_ML = (84, 130, 104, 255)


def macchinista(posa):
    """Una piccola caldaia di ghisa verde con le fasce d'ottone: berretto a righe con gli occhialoni,
    baffoni grigi, fazzoletto rosso al collo e qualche macchia di fuliggine."""
    t = posa.get("t", 0)
    W_, H_, ox, oy = 480, 900, 240, 880
    p = Pen(W_, H_, ox, oy, posa.get("scala", 1.0))
    a1, a2, k1, k2, bob, swing = passo(posa)
    br = respiro(posa, 1.8, 3)
    p.push(dy=bob)
    for hx, a, k in () if posa.get("seduto") else ((-44, a2, k2), (44, a1, k1)):
        gamba(p, hx, -150, 72, 70, a, k, (40, 50, 80, 255), (30, 24, 20, 255), w=22)
    (sa1, sg1), (sa2, sg2) = pose_braccia(posa, swing)
    braccio(p, -118, -330 + br, 70, 64, sa1, sg1, FERRO_M, (230, 130, 50, 255), w=24, r_mano=22)
    tilt = posa.get("inclina", 0) + 2 * math.sin(t * 1.6)
    p.push(rot=tilt, px=0, py=-160)
    # corpo-caldaia
    p.rrect(-130, -470 + br, 130, -150, 60, FERRO_M)
    p.line([(-80, -440 + br), (-80, -180)], FERRO_ML, 14, caps=False)
    for y in (-420, -250):
        p.rrect(-134, y + br, 134, y + 26 + br, 10, BRASS, lw=5)
        for x in (-100, -50, 0, 50, 100):
            p.dot(x, y + 13 + br, 6, BRASS_L)
    # manometro sulla pancia
    p.ell(60, -320 + br, 34, 34, (250, 248, 240, 255), lw=6)
    ang = math.radians(-60 + 40 * math.sin(t * 3))
    p.line([(60, -320 + br), (60 + 24 * math.cos(ang), -320 + br + 24 * math.sin(ang))], (200, 40, 40, 255), 5)
    # fazzoletto rosso
    p.poly([(-90, -470 + br), (90, -470 + br), (0, -400 + br)], (210, 50, 50, 255), lw=6)
    # testa: il portello tondo della caldaia
    cy = -580 + br
    p.ell(0, cy, 120, 112, (70, 110, 90, 255))
    p.ell(0, cy, 96, 90, (236, 214, 190, 255), lw=6)
    p.ell(-50, cy - 42, 24, 12, (255, 240, 220, 255), lw=0)
    for x, y in ((-74, cy + 30), (64, cy - 50), (30, cy + 66)):
        p.ell(x, y, 16, 9, (90, 80, 76, 160), lw=0)       # fuliggine
    occhi(p, [(-36, cy - 10), (36, cy - 10)], 20, 23, posa, (236, 214, 190, 255), brow_col=(120, 120, 120, 255), brow_th=10)
    for sx in (-1, 1):                                     # baffoni grigi
        p.poly([(0, cy + 30), (sx * 30, cy + 22), (sx * 78, cy + 40), (sx * 70, cy + 58), (sx * 26, cy + 48)], (190, 190, 196, 255), lw=5)
    bocca(p, 0, cy + 66, 26, posa)
    # berretto a righe con gli occhialoni
    p.rrect(-100, cy - 168, 100, cy - 86, 30, (250, 250, 250, 255), lw=6)
    for x in (-70, -30, 10, 50):
        p.rrect(x, cy - 164, x + 18, cy - 90, 4, (60, 90, 170, 255), lw=0)
    p.rrect(-116, cy - 98, 80, cy - 78, 8, (60, 90, 170, 255), lw=5)
    for x in (-38, 38):
        p.ell(x, cy - 132, 26, 22, (150, 200, 230, 255), lw=6)
    p.line([(-12, cy - 132), (12, cy - 132)], INK, 6, caps=False)
    # comignolo-pennacchio di vapore
    for k in range(3):
        r = 18 + k * 8
        yy = cy - 200 - k * 40 - 10 * math.sin(t * 2 + k)
        p.ell(20 + k * 14, yy, r, r * 0.8, (240, 240, 245, 200), lw=3)
    p.pop()
    braccio(p, 118, -330 + br, 70, 64, sa2, sg2, FERRO_M, (230, 130, 50, 255), w=24, r_mano=22)
    p.pop()
    return _finish(p, posa, ox, oy)
