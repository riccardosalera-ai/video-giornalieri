"""Musichetta allegra di sottofondo generata dal codice (nessun diritto d'autore).

Ogni giorno cambia tonalita', tempo e melodia, ma lo stile resta lo stesso:
ukulele pizzicato, marimba, basso morbido e percussioni leggere.
"""
import zlib
import numpy as np

SR = 24000
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def _f(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def _pluck(f, dur, bright=1.0):
    t = np.arange(int(dur * SR)) / SR
    sig = sum((0.6 / k) * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3 + 2.5 * k * bright)) for k in range(1, 6))
    return sig * np.minimum(1, t / 0.004)


def _marimba(f, dur):
    t = np.arange(int(dur * SR)) / SR
    sig = np.sin(2 * np.pi * f * t) * np.exp(-t * 6) + 0.25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 18)
    return sig * np.minimum(1, t / 0.003)


def _bass(f, dur):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3) * np.minimum(1, t / 0.01)


def _kick(dur=0.25):
    t = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * (55 + 90 * np.exp(-t * 30)) * t) * np.exp(-t * 14)


def _noise(dur, decay, rng):
    t = np.arange(int(dur * SR)) / SR
    n = rng.standard_normal(len(t))
    n = np.diff(np.concatenate([[0], n]))  # un po' piu' acuto
    return n * np.exp(-t * decay)


def _add(buf, sig, at, gain):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += gain * sig[: j - i]


def genera(durata, seed="x"):
    rng = np.random.default_rng(zlib.crc32(seed.encode()))
    bpm = float(rng.choice([104, 110, 116, 120]))
    beat = 60 / bpm
    root = 60 + int(rng.choice([0, 2, 5, 7, -3]))  # tonalita' del giorno
    progs = [[0, 7, 9, 5], [0, 5, 7, 0], [0, 9, 5, 7], [5, 7, 0, 0]]
    prog = progs[int(rng.integers(len(progs)))]
    scale = [0, 2, 4, 7, 9, 12, 14, 16]  # pentatonica maggiore
    n = int(durata * SR) + SR
    buf = np.zeros(n, dtype=np.float64)
    melody = [int(rng.choice(scale)) if rng.random() > 0.3 else None for _ in range(16)]
    bars = int(durata / (4 * beat)) + 2
    for bar in range(bars):
        t0 = bar * 4 * beat
        deg = prog[bar % len(prog)]
        minor = deg == 9
        chord = [root + deg, root + deg + (3 if minor else 4), root + deg + 7]
        # ukulele: pennata su 1, 2e, 3, 4
        for b in (0, 1.5, 2, 3):
            for k, note in enumerate(chord):
                _add(buf, _pluck(_f(note + 12), beat * 1.5), t0 + b * beat + k * 0.012, 0.10)
        # basso sui tempi 1 e 3
        for b in (0, 2):
            _add(buf, _bass(_f(root + deg - 24), beat * 1.8), t0 + b * beat, 0.35)
        # marimba: melodia a crome, ripetuta ogni 2 battute con piccole variazioni
        for i in range(8):
            m = melody[(bar % 2) * 8 + i]
            if m is not None:
                _add(buf, _marimba(_f(root + 12 + m), beat), t0 + i * beat / 2, 0.16)
        # percussioni
        for b in (0, 2):
            _add(buf, _kick(), t0 + b * beat, 0.35)
        for b in (1, 3):
            _add(buf, _noise(0.15, 30, rng), t0 + b * beat, 0.12)
        for i in range(8):
            _add(buf, _noise(0.05, 90, rng), t0 + i * beat / 2, 0.04 if i % 2 else 0.06)
    buf = buf[: int(durata * SR)]
    # attacco e chiusura sfumati
    fade = int(0.8 * SR)
    buf[:fade] *= np.linspace(0, 1, fade)
    buf[-fade:] *= np.linspace(1, 0, fade)
    return (buf / (np.abs(buf).max() or 1)).astype(np.float32)


def mix(voce, durata, seed, volume=0.16, abbassa=0.35):
    """Aggiunge la musica sotto la voce, abbassandola mentre i personaggi parlano."""
    mus = genera(durata, seed)
    n = min(len(voce), len(mus))
    hop = 480
    env = np.abs(voce[:n])
    env = np.repeat([env[i:i + hop].mean() for i in range(0, n, hop)], hop)[:n]
    speaking = (env > 0.02).astype(np.float32)
    k = int(0.25 * SR)  # transizioni morbide
    smooth = np.convolve(speaking, np.ones(k) / k, mode="same")
    gain = volume * (1 - (1 - abbassa) * np.clip(smooth * 2, 0, 1))
    out = voce.copy()
    out[:n] += mus[:n] * gain
    return out
