"""Monta il video verticale 1080x1920 con le marionette, la voce e i sottotitoli.

La bocca segue il volume della voce reale; i sottotitoli scorrono a blocchi di
4 parole e stanno a meta' schermo, fuori dalle zone coperte da TikTok/Reels.
"""
import io, math, os, random, re, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import music
import puppets
import scenes
from cast import CAST

W, H, FPS, SR = 1080, 1920, 30, 24000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, "assets/fonts/Inter-ExtraBold.otf")
FONT_B = os.path.join(ROOT, "assets/fonts/Inter-Bold.otf")
INK = (8, 6, 12)
GAP, START, OUTRO, MAX_LEN = 0.25, 0.6, 2.4, 59.0


# ------------------------------------------------------------------ audio
def read_wav(data, trim=True):
    with wave.open(io.BytesIO(data)) as w:
        rate, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16 if sw == 2 else np.int32).astype(np.float32)
    a /= 32768.0 if sw == 2 else 2147483648.0
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    if rate != SR:
        x = np.linspace(0, len(a) - 1, int(len(a) * SR / rate))
        a = np.interp(x, np.arange(len(a)), a).astype(np.float32)
    return trim_silence(a) if trim else a


def trim_silence(a):
    """Taglia i silenzi a inizio e fine battuta."""
    loud = np.where(np.abs(a) > 0.02)[0]
    if len(loud):
        a = a[max(0, loud[0] - 1200): loud[-1] + 2400]
    return a


def split_on_pauses(a, n, testi=None):
    """Divide una registrazione con n frasi nelle n frasi, tagliando nelle n-1 pause piu' lunghe.
    Se le pause non bastano, taglia in proporzione alla lunghezza dei testi nel punto piu' silenzioso vicino."""
    if n <= 1:
        return [trim_silence(a)]
    hop = int(0.02 * SR)
    energy = np.array([np.abs(a[i:i + hop]).mean() for i in range(0, len(a) - hop, hop)])
    if not len(energy):
        return None
    quiet = energy < max(0.01, np.percentile(energy, 90) * 0.06)
    loud_idx = np.where(~quiet)[0]
    if len(loud_idx) == 0:
        return None
    first, last = loud_idx[0], loud_idx[-1]
    runs, start = [], None
    for i in range(first, last + 1):
        if quiet[i] and start is None:
            start = i
        elif not quiet[i] and start is not None:
            runs.append((i - start, start, i)); start = None
    # per ogni taglio atteso (in proporzione alla lunghezza dei testi) scelgo la pausa vicina piu' lunga
    w = np.array([len(t) for t in testi]) if testi else np.ones(n)
    expected = first + (last - first) * np.cumsum(w)[:-1] / w.sum()
    span = (last - first) / n
    cuts, used = [], set()
    for e in expected:
        best, score = None, -1e9
        for j, (ln, s0, e0) in enumerate(runs):
            if j in used or ln * hop / SR < 0.12:
                continue
            mid = (s0 + e0) / 2
            sc = ln * hop / SR - 1.5 * abs(mid - e) / max(span, 1)
            if abs(mid - e) < span * 0.6 and sc > score:
                best, score = j, sc
        if best is None:
            break
        used.add(best)
        cuts.append(((runs[best][1] + runs[best][2]) // 2) * hop)
    if len(cuts) == n - 1:
        return [trim_silence(p) for p in np.split(a, sorted(cuts))]
    # ripiego: tagli proporzionali ai testi, spostati sul punto piu' silenzioso entro 0,4 s
    pos = first + (last - first) * np.cumsum(w)[:-1] / w.sum()
    win = int(0.4 * SR / hop)
    cuts = []
    for p in pos.astype(int):
        lo, hi = max(first, p - win), min(last, p + win)
        cuts.append((lo + int(np.argmin(energy[lo:hi + 1]))) * hop)
    return [trim_silence(p) for p in np.split(a, sorted(cuts))]


def babble(text, pitch):
    """Borbottio da marionetta, usato solo se la voce non e' disponibile."""
    out = []
    for w in text.split():
        for _ in range(max(1, len(re.findall(r"[aeiouàèéìòóù]+", w.lower())))):
            d = random.uniform(0.13, 0.19)
            tt = np.arange(int(d * SR)) / SR
            f = pitch * random.choice([0.9, 1.0, 1.12, 1.25])
            ph = 2 * np.pi * f * tt
            sig = 0.5 * np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.2 * np.sign(np.sin(ph))
            env = np.minimum(1, tt / 0.015) * np.minimum(1, (d - tt) / 0.04)
            out.append(0.3 * sig * env)
        out.append(np.zeros(int(0.04 * SR)))
    return np.concatenate(out).astype(np.float32)


def build_timeline(battute, voci, coda=0.0):
    """Posiziona le battute una dopo l'altra. Restituisce (battute con tempi, audio, durata)."""
    t, lines, clips = START, [], []
    for b, a in zip(battute, voci):
        t += b.get("pausa_prima", 0)
        dur = len(a) / SR
        if t + dur + OUTRO > MAX_LEN and lines:
            print("Battuta tagliata per restare sotto i 60 secondi:", b["testo"])
            continue
        lines.append({**b, "start": t, "end": t + dur, "audio": a})
        clips.append((t, a))
        t += dur + GAP
    total = t - GAP + coda + OUTRO
    audio = np.zeros(int(total * SR) + SR, dtype=np.float32)
    for t0, a in clips:
        i = int(t0 * SR)
        audio[i:i + len(a)] += a
    peak = np.abs(audio).max() or 1
    audio = audio / peak * 0.9
    for ln in lines:
        # inviluppo del volume per la bocca (un valore per frame)
        a = np.abs(ln["audio"])
        hop = SR // FPS
        env = np.array([a[i:i + hop].mean() for i in range(0, len(a), hop)]) if len(a) else np.zeros(1)
        ln["env"] = env / (np.percentile(env, 95) or 1)
        # tempi delle parole: distribuite solo sui tratti in cui la voce parla davvero
        words = ln["testo"].split()
        weights = np.array([len(w) + 1 for w in words], dtype=float)
        cum = np.concatenate([[0], np.cumsum(weights)])[:-1] / weights.sum()
        voiced = ln["env"] > 0.12
        vcum = np.cumsum(voiced) / max(1, voiced.sum())
        ln["words"] = []
        for i, w in enumerate(words):
            k = int(np.searchsorted(vcum, cum[i] + 1e-9))
            ln["words"].append((w, ln["start"] + min(k, len(vcum) - 1) / FPS))
    return lines, audio, total


def _bp(x, lo, hi):
    """Filtro passa-banda semplice nel dominio delle frequenze."""
    f = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    f[(fr < lo) | (fr > hi)] = 0
    return np.fft.irfft(f, len(x)).astype(np.float32)


def _snare(rng, vel=1.0, dur=0.18):
    n = int(dur * SR); tt = np.arange(n) / SR
    corpo = np.sin(2 * np.pi * 185 * tt) * np.exp(-tt * 30)
    cordiera = _bp(rng.standard_normal(n), 1500, 9000) * np.exp(-tt * 22)
    return (vel * (0.5 * corpo + 0.9 * cordiera)).astype(np.float32)


def _tom(f0, dur=0.35):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = f0 * (1 + 0.5 * np.exp(-tt * 25))  # l'intonazione scende dopo il colpo, come una pelle vera
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-tt * 9) + 0.15 * np.sin(2 * ph) * np.exp(-tt * 14)).astype(np.float32)


def _piatto(rng, dur=1.8):
    n = int(dur * SR); tt = np.arange(n) / SR
    metallo = np.zeros(n)
    for f in (3150, 3620, 4210, 4890, 5530, 6370, 7110, 8240):  # parziali inarmoniche
        metallo += np.sign(np.sin(2 * np.pi * f * tt + rng.uniform(0, 6)))
    sig = _bp(metallo * 0.15 + rng.standard_normal(n) * 0.6, 3000, 12000)
    att = np.minimum(1, tt / 0.004)
    return (sig * att * (0.75 * np.exp(-tt * 3.0) + 0.25 * np.exp(-tt * 0.9))).astype(np.float32)


def sfx_rullo(dur):
    """Rullo di tamburo che cresce: accompagna la suspense prima della battuta."""
    rng = np.random.default_rng(3)
    out = np.zeros(int((dur + 0.3) * SR), dtype=np.float32)
    t = 0.0
    while t < dur:
        k = t / dur
        sn = _snare(rng, 0.25 + 0.55 * k + rng.uniform(-0.05, 0.05), 0.12)
        i = int(t * SR); out[i:i + len(sn)] += sn[:len(out) - i]
        t += 0.055 + rng.uniform(-0.006, 0.006)
    return out * 0.8


def sfx_badumtss():
    """Ba-dum-tss del cabaret: due colpi di tom e il piatto."""
    rng = np.random.default_rng(7)
    out = np.zeros(int(2.2 * SR), dtype=np.float32)
    colpi = [(0.0, _tom(150)), (0.0, _snare(rng, 0.5)), (0.17, _tom(105) * 1.1), (0.36, _piatto(rng) * 0.9), (0.36, _snare(rng, 0.7))]
    for t0, sig in colpi:
        i = int(t0 * SR); out[i:i + len(sig)] += sig[:len(out) - i]
    return out / max(1e-6, float(np.abs(out).max())) * 0.9


def sfx_tick(acuto=False):
    n = int(0.09 * SR); tt = np.arange(n) / SR
    f = 1500 if acuto else 1000
    return (0.5 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 45)).astype(np.float32)


def write_wav(path, audio):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())


def mouth_level(ln, t):
    i = int((t - ln["start"]) * FPS)
    if i < 0 or i >= len(ln["env"]):
        return 0
    v = ln["env"][i]
    return 2 if v > 0.55 else 1 if v > 0.18 else 0


# ------------------------------------------------------------------ scena
def background():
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
    d.rectangle([0, 1560, W, H], fill=(170, 105, 62))
    d.rectangle([0, 1540, W, 1600], fill=(196, 128, 80), outline=INK, width=10)
    return bg


def fit_font(d, text, path, size, maxw):
    while size > 30:
        f = ImageFont.truetype(path, size)
        if d.textlength(text, font=f) <= maxw:
            return f
        size -= 4
    return ImageFont.truetype(path, size)


ETICHETTE = {"notizia": "LA NOTIZIA DEL GIORNO", "freddura": "LA FREDDURA DEL GIORNO", "quiz": "IL QUIZ DEL GIORNO"}
FINALI = {
    "notizia": ("CI VEDIAMO DOMANI!", "Segui Gino e Lia per la prossima notizia"),
    "freddura": ("BA-DUM-TSS!", "Domani un'altra freddura con Lampo"),
    "quiz": ("A, B O C? SCRIVILO!", "Seguici: domani la soluzione con Dado"),
}


def header(title, date, formato="notizia"):
    hd = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(hd)
    d.rounded_rectangle([60, 80, W - 60, 260], 40, fill=INK)
    et = f"{ETICHETTE[formato]} · {date.upper()}"
    d.text((W // 2, 130), et, font=fit_font(d, et, FONT, 40, W - 200), fill=(255, 200, 80), anchor="mm")
    d.text((W // 2, 205), title, font=fit_font(d, title, FONT, 62, W - 180), fill=(255, 255, 255), anchor="mm")
    return hd


def subtitle(frame, ln, t):
    shown = [w for w in ln["words"] if w[1] <= t]
    if not shown:
        return
    blk = (len(shown) - 1) // 4
    chunk = [w[0].upper() for w in ln["words"][blk * 4: blk * 4 + 4]]
    d = ImageDraw.Draw(frame)
    f = ImageFont.truetype(FONT, 76)
    rows, cur = [], ""
    for w in chunk:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f) > W - 140 and cur:
            rows.append(cur); cur = w
        else:
            cur = test
    rows.append(cur)
    box_w = max(d.textlength(r, font=f) for r in rows) + 70
    back = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    ImageDraw.Draw(back).rounded_rectangle([W // 2 - box_w / 2, 690, W // 2 + box_w / 2, 690 + 90 * len(rows)], 30, fill=(8, 6, 12, 150))
    frame.alpha_composite(back)
    d = ImageDraw.Draw(frame)
    for i, r in enumerate(rows):
        d.text((W // 2, 735 + i * 90), r, font=f, fill=(255, 255, 255), stroke_width=9, stroke_fill=INK, anchor="mm")
    d.rounded_rectangle([W // 2 - 110, 630, W // 2 + 110, 680], 25, fill=CAST[ln["chi"]]["colore"], outline=INK, width=5)
    d.text((W // 2, 655), ln["chi"], font=ImageFont.truetype(FONT_B, 40), fill=INK, anchor="mm")


def _righe(d, testo, font, maxw):
    rows, cur = [], ""
    for w in testo.split():
        test = (cur + " " + w).strip()
        if d.textlength(test, font=font) > maxw and cur:
            rows.append(cur); cur = w
        else:
            cur = test
    return rows + [cur]


def quiz_card(q, giusta=None, sc=1.0):
    """Cartellone con domanda e 3 risposte; se giusta e' indicata, la evidenzia in verde."""
    card = Image.new("RGBA", (W - 120, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    fq, fo = ImageFont.truetype(FONT, 50), ImageFont.truetype(FONT_B, 46)
    righe = _righe(d, q["domanda"], fq, card.width - 90)[:3]
    y = 40 + 62 * len(righe) + 30
    alt = y + 3 * 112 + 10
    d.rounded_rectangle([4, 4, card.width - 4, alt], 40, fill=(70, 120, 235), outline=INK, width=8)
    for i, r in enumerate(righe):
        d.text((card.width // 2, 70 + i * 62), r, font=fq, fill=(255, 255, 255), anchor="mm")
    for i, (lett, testo) in enumerate(zip("ABC", q["opzioni"])):
        ok = giusta is not None and lett == giusta
        no = giusta is not None and not ok
        fill = (90, 205, 110) if ok else (200, 205, 215) if no else (255, 255, 255)
        d.rounded_rectangle([40, y, card.width - 40, y + 96], 30, fill=fill, outline=INK, width=6)
        d.text((95, y + 48), lett, font=ImageFont.truetype(FONT, 54), fill=INK, anchor="mm")
        f = fit_font(d, testo, FONT_B, 46, card.width - 230)
        d.text((150, y + 48), testo + ("  ✓" if ok else ""), font=f, fill=INK, anchor="lm")
        y += 112
    card = card.crop((0, 0, card.width, alt + 6))
    if sc < 0.999:
        card = card.resize((max(1, int(card.width * sc)), max(1, int(card.height * sc))), Image.BILINEAR)
    return card


def puppet_frame(parts, mouth, blink, scale):
    img = puppets.compose(parts, f"m{mouth}", blink)
    if scale != 1:
        img = img.resize((int(img.width * scale), int(img.height * scale)), Image.BILINEAR)
    return img


def render(copione, voci, date_label, out_path, tmpdir="/tmp"):
    random.seed(date_label)
    formato = copione.get("formato", "notizia")
    CONTO = 5.0 if formato == "quiz" else 0.0
    lines, audio, total = build_timeline(copione["battute"], voci, coda=CONTO)
    # effetti: ba-dum-tss dopo la battuta finale, tic del conto alla rovescia
    for j, ln in enumerate(lines):
        if ln.get("battuta_finale"):
            sfx = sfx_badumtss(); i = int((ln["end"] + 0.15) * SR)
            audio[i:i + len(sfx)] += sfx[:len(audio) - i] * 0.75
            if j > 0:  # rullo di tamburo durante la pausa di suspense
                t0 = lines[j - 1]["end"] + 0.15
                rl = sfx_rullo(max(0.5, ln["start"] - t0 - 0.2)); i = int(t0 * SR)
                audio[i:i + len(rl)] += rl[:len(audio) - i] * 0.5
    if CONTO:
        t_conto = lines[-1]["end"] + 0.3
        for k in range(5):
            sfx = sfx_tick(k == 4); i = int((t_conto + k) * SR)
            audio[i:i + len(sfx)] += sfx
    else:
        t_conto = None
    wav_path = os.path.join(tmpdir, "voce.wav")
    audio = music.mix(audio, len(audio) / SR, date_label + copione.get("titolo_schermo", ""))
    audio = audio / max(1.0, float(np.abs(audio).max()) / 0.95)
    write_wav(wav_path, audio)
    presenti = [k for k in CAST if CAST[k].get("formato", "notizia") == formato
                and (not CAST[k].get("ospite") or any(b["chi"] == k for b in copione["battute"]))]
    acc = copione.get("accessori", {}) or {}
    parts = {k: CAST[k]["parts"](acc.get(k, [])) for k in presenti}
    parts_acceso = {"LAMPO": CAST["LAMPO"]["parts"](acc.get("LAMPO", []), acceso=True)} if "LAMPO" in presenti else {}
    t_luce = next((l["start"] for l in lines if l.get("battuta_finale")), None)
    # disposizione: centro (x) e scala di ogni personaggio
    if len(presenti) == 1:
        layout = {presenti[0]: (540, 1.12) if formato == "freddura" else (390, 0.9)}
    elif len(presenti) == 3:
        layout = {"GINO": (225, 0.82), "LIA": (865, 0.82), "TINA": (545, 0.78)}
    else:
        layout = {"GINO": (287, 0.95), "LIA": (807, 0.95)}
    order = sorted(presenti, key=lambda k: CAST[k].get("ospite", False))  # l'ospite davanti
    bg, hd = scenes.disegna(copione.get("ambientazione", "cucina"), date_label), header(copione["titolo_schermo"], date_label, formato)
    shadow = Image.new("RGBA", (440, 60), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse([0, 0, 440, 60], fill=(0, 0, 0, 70))
    shadow = shadow.filter(ImageFilter.GaussianBlur(6))
    blinks = {k: sorted(random.uniform(0, total) for _ in range(int(total / 2.5))) for k in CAST}
    f_end = ImageFont.truetype(FONT, 70)

    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", wav_path, "-c:v", "libx264", "-preset", "medium",
                           "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "44100",
                           "-shortest", "-movflags", "+faststart", out_path], stdin=subprocess.PIPE)
    zoom, zcx = 1.0, float(W // 2)
    state = {k: {"act": 0.0, "en": 0.0} for k in presenti}
    f_end2 = ImageFont.truetype(FONT_B, 40)
    margin = 90
    for fi in range(int(total * FPS)):
        t = fi / FPS
        cur = next((l for l in lines if l["start"] - 0.1 <= t <= l["end"] + 0.2), None)
        frame = bg.copy().convert("RGBA")
        for who in order:
            st = state[who]
            speaking = cur is not None and cur["chi"] == who
            m = mouth_level(cur, t) if speaking else 0
            # inviluppo del volume ammorbidito: guida i movimenti del corpo senza scatti
            raw = 0.0
            if speaking:
                i = int((t - cur["start"]) * FPS)
                raw = float(min(1.2, cur["env"][i])) if 0 <= i < len(cur["env"]) else 0.0
            st["en"] += (raw - st["en"]) * 0.18
            st["act"] += ((1.0 if speaking else 0.0) - st["act"]) * 0.08
            blink = any(b <= t < b + 0.12 for b in blinks[who])
            k = min(1, t / 0.6)
            pop = 1 - math.exp(-6 * k) * math.cos(10 * k) if t < 0.6 else 1
            lazy = who == "GINO"  # il pigrone si muove piu' lento
            breathe = 1 + 0.012 * math.sin(t * (1.6 if lazy else 2.2) + (0 if lazy else 1.5))
            s = layout[who][1] * breathe * (1 + 0.018 * st["en"]) * max(0.01, pop)
            pp = parts_acceso[who] if who in parts_acceso and t_luce is not None and t >= t_luce else parts[who]
            img = puppet_frame(pp, m, blink, s)
            idle = 1.5 if lazy else -1.2
            sway = (1.8 * math.sin(t * 2.3)) if lazy else (2.4 * math.sin(t * 3.4 + 1))
            tilt = idle * (1 - st["act"]) + sway * st["act"]
            # rotazione attorno ai piedi: il personaggio resta appoggiato a terra
            padded = Image.new("RGBA", (img.width + 2 * margin, img.height + margin), (0, 0, 0, 0))
            padded.alpha_composite(img, (margin, margin))
            img = padded.rotate(tilt, resample=Image.BICUBIC, center=(padded.width / 2, padded.height))
            cx = layout[who][0]
            hop = -12 * st["en"] * st["act"]
            frame.alpha_composite(shadow, (cx - 220, 1540))
            frame.alpha_composite(img, (int(round(cx - img.width / 2)), int(round(1580 - img.height + hop))))
        target = (1.06 if len(presenti) == 2 else 1.03) if cur and formato == "notizia" else 1.0
        zoom += (target - zoom) * 0.05
        tcx = W / 2 if not cur else W / 2 + (layout[cur["chi"]][0] - W / 2) * 0.45
        zcx += (tcx - zcx) * 0.05
        if zoom > 1.0005:  # zoom con coordinate decimali: nessun salto di pixel
            cw, ch = W / zoom, H / zoom
            x0 = min(max(0.0, zcx - cw / 2), W - cw)
            y0 = (H - ch) * 0.55
            frame = frame.transform((W, H), Image.AFFINE, (1 / zoom, 0, x0, 0, 1 / zoom, y0), resample=Image.BILINEAR)
        frame.alpha_composite(hd)
        # cartellone del quiz: soluzione di ieri, poi domanda di oggi (resta fino alla fine)
        qc = None
        for ln in lines:
            if ln.get("mostra_soluzione") and ln["start"] - 0.2 <= t <= ln["end"] + 0.3:
                qc = (copione["quiz_ieri"], copione["quiz_ieri"]["giusta"], t - ln["start"] + 0.2)
            if ln.get("mostra_quiz") and t >= ln["start"] - 0.2:
                qc = (copione["quiz"], None, t - ln["start"] + 0.2)
        if qc:
            k = min(1.0, max(0.0, qc[2]) / 0.35)
            card = quiz_card(qc[0], qc[1], 1 - math.exp(-5 * k) * math.cos(8 * k) if k < 1 else 1.0)
            frame.alpha_composite(card, (W // 2 - card.width // 2, 290))
        if t_conto is not None and t_conto <= t < t_conto + CONTO:
            n = 5 - int(t - t_conto)
            k = (t - t_conto) % 1
            sz = int(230 * (1.25 - 0.25 * min(1, k / 0.25)))
            d = ImageDraw.Draw(frame)
            d.ellipse([860 - 125, 1150 - 125, 860 + 125, 1150 + 125], fill=(255, 200, 80), outline=INK, width=10)
            d.text((860, 1150), str(n), font=ImageFont.truetype(FONT, int(sz * 0.8)), fill=INK, anchor="mm")
        if cur and qc is None:
            subtitle(frame, cur, t)
        for j, ln in enumerate(lines):
            if ln.get("battuta_finale") and j > 0 and lines[j - 1]["end"] + 0.2 < t < ln["start"]:
                d = ImageDraw.Draw(frame)
                d.rounded_rectangle([W // 2 - 170, 700, W // 2 + 170, 820], 60, fill=(255, 255, 255), outline=INK, width=8)
                for k in range(3):
                    on = int((t - lines[j - 1]["end"]) * 3) % 4 > k
                    r = 22 if on else 14
                    d.ellipse([W // 2 - 90 + k * 90 - r, 760 - r, W // 2 - 90 + k * 90 + r, 760 + r], fill=INK if on else (190, 190, 200))
        te = t - (total - OUTRO + 0.1)
        if te > 0:
            k = min(1.0, te / 0.35)
            sc = 1 - math.exp(-5 * k) * math.cos(8 * k)
            card = Image.new("RGBA", (W - 160, 230), (0, 0, 0, 0))
            cd = ImageDraw.Draw(card)
            cd.rounded_rectangle([4, 4, card.width - 4, card.height - 4], 44, fill=(255, 200, 80), outline=INK, width=8)
            cd.text((card.width // 2, 92), FINALI[formato][0], font=f_end, fill=INK, anchor="mm")
            cd.text((card.width // 2, 165), FINALI[formato][1], font=f_end2, fill=INK, anchor="mm")
            if sc > 0.02:
                card = card.resize((max(1, int(card.width * sc)), max(1, int(card.height * sc))), Image.BILINEAR)
                frame.alpha_composite(card, (W // 2 - card.width // 2, (1080 if formato == "quiz" else 750) - card.height // 2))
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError("ffmpeg non e' riuscito a creare il video")
    print(f"Video creato: {out_path} ({total:.1f} s)")
    return total
