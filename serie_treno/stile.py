"""Stile "gommoso" da pupazzo: ogni parte disegnata diventa un volume morbido.

Prende un'immagine RGBA disegnata a tinte piatte con i contorni scuri e:
- gonfia ogni zona di colore (piu' chiara al centro, ombreggiata sui bordi),
- aggiunge la luce dall'alto a sinistra e un riflesso lucido, come gomma o plastilina,
- ammorbidisce i contorni (marrone-viola scuro invece del nero, leggermente sfumati),
- aggiunge una grana leggera da pupazzo di feltro.
"""
import numpy as np
from PIL import Image, ImageFilter

INK_SOFT = np.array([58, 34, 52], np.float32)
_GRANA = {}


def _grana(h, w):
    key = (h // 64 + 1, w // 64 + 1)
    if key not in _GRANA:
        rng = np.random.default_rng(5)
        g = rng.normal(0, 1, (key[0] * 64, key[1] * 64)).astype(np.float32)
        g = np.asarray(Image.fromarray(((g * 20) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), np.float32)
        _GRANA[key] = (g - 128) / 128
    return _GRANA[key][:h, :w]


def gomma(im, scala=1.0, forza=1.0, lucido=1.0, contorno=True):
    if im.width < 4 or im.height < 4:
        return im
    a = np.asarray(im, np.float32)
    rgb, al = a[..., :3], a[..., 3]
    lum = rgb.max(axis=2)
    ink = (lum < 46) & (al > 40)
    fill = ((al > 140) & ~ink).astype(np.uint8) * 255
    r = max(2.0, 9 * scala)
    hmap = np.asarray(Image.fromarray(fill).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
    hmap = hmap ** 0.7
    gy, gx = np.gradient(hmap)
    lx, ly = -0.62, -0.78
    diff = -(gx * lx + gy * ly) * (14 / max(0.5, scala) ** 0.15)
    shade = 0.70 + 0.30 * hmap + diff * 0.9 * forza
    out = rgb * shade[..., None]
    spec = np.clip(diff - 0.10, 0, None) * hmap
    out += (255 * np.clip(spec * 3.2 * lucido, 0, 0.55))[..., None]
    out *= (1 + 0.035 * _grana(*al.shape))[..., None]
    if contorno:
        out[ink] = INK_SOFT + 0.25 * (rgb[ink] - INK_SOFT)
    res = np.dstack([np.clip(out, 0, 255), al]).astype(np.uint8)
    img = Image.fromarray(res, "RGBA")
    return img
