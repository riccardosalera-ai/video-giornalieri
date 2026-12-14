"""Divide la registrazione di un personaggio nelle sue battute.

Sceglie i tagli tra le pause con la programmazione dinamica: ogni battuta deve
durare in proporzione alle sue sillabe, e i tagli preferiscono le pause lunghe
(nel copione chiediamo una pausa di un secondo e mezzo tra le battute).
"""
import re
import numpy as np

SR = 24000


def sillabe(testo):
    return max(1, len(re.findall(r"[aeiouàèéìòóùy]+", testo.lower())))


def pause(a, minimo=0.25):
    hop = int(0.02 * SR)
    e = np.array([np.abs(a[i:i + hop]).mean() for i in range(0, len(a) - hop, hop)])
    q = e < max(0.008, np.percentile(e, 90) * 0.06)
    loud = np.where(~q)[0]
    first, last = loud[0], loud[-1]
    runs, s = [], None
    for i in range(first, last + 1):
        if q[i] and s is None:
            s = i
        elif not q[i] and s is not None:
            if (i - s) * 0.02 >= minimo:
                runs.append((s * 0.02, i * 0.02))
            s = None
    return first * 0.02, (last + 1) * 0.02, runs


def dividi(a, testi):
    n = len(testi)
    t0, t1, runs = pause(a)
    if n == 1:
        return [(t0, t1)]
    syl = np.array([sillabe(t) for t in testi], dtype=float)
    # velocita' media (sillabe al secondo) stimata togliendo le n-1 pause piu' lunghe
    longest = sorted((e - s for s, e in runs), reverse=True)[: n - 1]
    rate = syl.sum() / max(1e-3, (t1 - t0) - sum(longest))
    P = len(runs)
    INF = 1e18
    # best[k][j]: costo minimo con k tagli, l'ultimo al run j
    best = np.full((n, P), INF)
    prev = np.full((n, P), -1, dtype=int)

    def seg_cost(start, end, k):
        dur = end - start
        exp = syl[k] / rate
        return ((dur - exp) / max(0.6, exp)) ** 2

    for j in range(P):
        best[1][j] = seg_cost(t0, runs[j][0], 0) - 1.5 * (runs[j][1] - runs[j][0])
    for k in range(2, n):
        for j in range(P):
            for i in range(j):
                if best[k - 1][i] >= INF:
                    continue
                c = best[k - 1][i] + seg_cost(runs[i][1], runs[j][0], k - 1) - 1.5 * (runs[j][1] - runs[j][0])
                if c < best[k][j]:
                    best[k][j], prev[k][j] = c, i
    tot = [best[n - 1][j] + seg_cost(runs[j][1], t1, n - 1) for j in range(P)]
    j = int(np.argmin(tot))
    cuts = []
    k = n - 1
    while k >= 1:
        cuts.append(j)
        j = prev[k][j]
        k -= 1
    cuts = cuts[::-1]
    out, start = [], t0
    for c in cuts:
        out.append((start, runs[c][0]))
        start = runs[c][1]
    out.append((start, t1))
    return out


def pezzi(a, testi, margine=0.06):
    res = []
    for s, e in dividi(a, testi):
        i0, i1 = max(0, int((s - margine) * SR)), min(len(a), int((e + margine * 2) * SR))
        res.append(a[i0:i1].copy())
    return res
