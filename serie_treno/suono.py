"""Suoni e musica della serie, generati dal codice (nessun diritto d'autore).

Il treno (ta-tam ta-tam), il ticchettio, la punzonatrice, la porta, il buio,
il battito del cuore e una musica da carillon misteriosa in tonalita' minore.
"""
import numpy as np

SR = 24000
RNG = np.random.default_rng(77)


def _t(d):
    return np.arange(int(d * SR)) / SR


def lowpass(x, cutoff):
    """Passa-basso a un polo (veloce, sufficiente per rumori)."""
    a = np.exp(-2 * np.pi * cutoff / SR)
    from scipy.signal import lfilter  # noqa
    return lfilter([1 - a], [1, -a], x)


def _lp(x, cutoff):
    try:
        return lowpass(x, cutoff)
    except Exception:
        k = max(1, int(SR / cutoff / 2))
        return np.convolve(x, np.ones(k) / k, mode="same")


def add(buf, sig, at, gain=1.0):
    i = int(at * SR)
    if i < 0:
        sig = sig[-i:]; i = 0
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += gain * sig[: j - i]


def note(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


# ------------------------------------------------------------------ effetti
def clac():
    t = _t(0.25)
    click = RNG.standard_normal(len(t)) * np.exp(-t * 90)
    ring = (np.sin(2 * np.pi * 2300 * t) + 0.6 * np.sin(2 * np.pi * 3700 * t)) * np.exp(-t * 30)
    return 0.6 * click + 0.35 * ring


def tick(acuto=True):
    t = _t(0.06)
    f = 3200 if acuto else 2400
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 120) + 0.3 * RNG.standard_normal(len(t)) * np.exp(-t * 200)


def rintocco(f=520):
    t = _t(3.0)
    s = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for a, m, d in ((1, 1, 1.2), (0.5, 2.76, 2.5), (0.3, 5.4, 4), (0.4, 0.5, 0.8)))
    return s * np.minimum(1, t / 0.005)


def porta():
    t = _t(1.1)
    f = 300 + 180 * np.sin(2 * np.pi * 1.2 * t) + 60 * np.sin(2 * np.pi * 7 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    creak = np.sign(np.sin(ph)) * 0.3 * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t))
    env = np.minimum(1, t / 0.1) * np.minimum(1, (1.1 - t) / 0.3)
    return _lp(creak * env, 2500) * 1.4


def pop():
    t = _t(0.3)
    f = 300 + 900 * t / 0.3
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)


def whoosh(d=2.0):
    t = _t(d)
    n = RNG.standard_normal(len(t))
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    return _lp(n, 900) * env * 2.5


def battito():
    out = np.zeros(int(0.9 * SR))
    for at, g in ((0, 1.0), (0.22, 0.7)):
        t = _t(0.25)
        add(out, np.sin(2 * np.pi * (60 + 30 * np.exp(-t * 30)) * t) * np.exp(-t * 18), at, g)
    return out


def ronzio(d=1.0):
    t = _t(d)
    s = np.sign(np.sin(2 * np.pi * 100 * t)) * 0.2 + 0.2 * np.sin(2 * np.pi * 200 * t)
    gate = (RNG.random(len(t) // 600 + 1) > 0.45).repeat(600)[: len(t)]
    return s * gate * 0.6


def colpo():
    """Accordo dissonante improvviso (lo 'stinger' dei colpi di scena)."""
    t = _t(3.0)
    s = np.zeros(len(t))
    for m in (38, 50, 53, 56, 61, 62):
        f = note(m)
        s += np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * f * 2 * t)) * np.exp(-t * 1.0)
    hit = RNG.standard_normal(len(t)) * np.exp(-t * 12) * 0.8
    boom = np.sin(2 * np.pi * (45 + 40 * np.exp(-t * 8)) * t) * np.exp(-t * 2.5) * 1.5
    return (s * 0.25 + _lp(hit, 2000) + boom) * 0.8


# ------------------------------------------------------------------ treno
def treno(d, volume=1.0, ritmo=0.62):
    """Rombo continuo + ta-tam ta-tam delle ruote sulle giunture."""
    n = int(d * SR)
    out = _lp(RNG.standard_normal(n), 160) * 1.6
    t = 0.3
    while t < d:
        for k, g in ((0, 1.0), (0.13, 0.8)):
            tt = _t(0.12)
            thump = np.sin(2 * np.pi * (90 + 60 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 30)
            clk = RNG.standard_normal(len(tt)) * np.exp(-tt * 70) * 0.4
            add(out, thump + _lp(clk, 1800), t + k, 0.8 * g)
        t += ritmo * 2
    return out * volume


# ------------------------------------------------------------------ musica
def _carillon(f, d):
    t = _t(d)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + 0.35 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 5) + 0.15 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 9)
    return s * np.minimum(1, t / 0.002)


def _pad(f, d):
    t = _t(d)
    s = sum(np.sin(2 * np.pi * f * k * (1 + det) * t) / k for k in (1, 2, 3) for det in (-0.003, 0.003))
    env = np.minimum(1, t / 1.2) * np.minimum(1, (d - t) / 1.2)
    return s * env


def _pizz(f, d=0.5):
    t = _t(d)
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 9)


MELODIA = [69, 72, 76, 74, 72, 71, 72, 69, None, 64, 65, 68, 71, 69, None, None]


def tema(d, bpm=92, root=50, tensione=0.0, carillon=True):
    """Valzer misterioso in re minore: carillon, pad e pizzicati."""
    beat = 60 / bpm
    out = np.zeros(int(d * SR) + SR)
    prog = [0, 0, 5, 5, 3, 3, 7, 7]  # i  iv  bVI(=3? semplificato)  V
    bar = 0
    t = 0
    while t < d:
        deg = prog[bar % len(prog)]
        minor = deg in (0, 5)
        chord = [root + deg, root + deg + (3 if minor else 4), root + deg + 7]
        add(out, _pizz(note(chord[0] - 12), 0.7), t, 0.5)
        for k in (1, 2):
            for m in chord[1:]:
                add(out, _pizz(note(m), 0.35), t + k * beat, 0.16)
        if bar % 2 == 0:
            for m in chord:
                add(out, _pad(note(m), 6 * beat), t, 0.05 + 0.05 * tensione)
        if carillon:
            for i in range(3):
                m = MELODIA[(bar * 3 + i) % len(MELODIA)]
                if m is not None:
                    add(out, _carillon(note(m + 12), 1.2), t + i * beat, 0.22)
        t += 3 * beat
        bar += 1
    if tensione > 0:
        tt = _t(d)
        drone = np.sin(2 * np.pi * note(38) * tt) + 0.5 * np.sin(2 * np.pi * note(38.3) * tt)
        add(out, drone * tensione * 0.25, 0)
    return out[: int(d * SR)]


def drone(d, f=note(38)):
    t = _t(d)
    s = np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 1.5 * 1.003 * t) + 0.3 * np.sin(2 * np.pi * f * 2.01 * t)
    s *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * t)
    env = np.minimum(1, t / 1.5) * np.minimum(1, (d - t) / 0.8)
    return s * env


def fade(x, a=0.5, b=0.5):
    n = len(x)
    ia, ib = min(n, int(a * SR)), min(n, int(b * SR))
    x = x.copy()
    if ia:
        x[:ia] *= np.linspace(0, 1, ia)
    if ib:
        x[-ib:] *= np.linspace(1, 0, ib)
    return x
