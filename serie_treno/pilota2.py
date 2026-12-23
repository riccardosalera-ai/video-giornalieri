"""Monta la puntata pilota di "L'ultimo treno per Fondovalle" (Notte 1).

    python serie_treno/pilota.py uscita.mp4 [--anteprima 12.5,40,61]

Le voci arrivano da serie_treno/voci_pilota/<PERSONAGGIO>.wav (una registrazione
per personaggio, divisa nelle battute da dividi.py). La regia e' la SCALETTA qui
sotto: scene, inquadrature, movimenti, espressioni ed effetti per ogni battuta.
"""
import json, math, os, random, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import personaggi as P  # noqa: E402
import scenografie as S  # noqa: E402
import stile  # noqa: E402
import suono as A  # noqa: E402
import dividi  # noqa: E402
from render import read_wav  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, 24000
F_TIT = os.path.join(HERE, "font", "AbrilFatface-Regular.ttf")
F_TYPE = os.path.join(HERE, "font", "SpecialElite-Regular.ttf")
F_SUB = os.path.join(ROOT, "assets", "fonts", "Inter-ExtraBold.otf")
INK = (14, 10, 22)

COLORE = {"TIC": (130, 170, 255), "FIAMMETTA": (255, 176, 70), "OMBRELLO": (180, 196, 236),
          "PIUMA": (226, 160, 246), "TOMO": (130, 226, 170), "MESTOLO": (245, 245, 245),
          "FONO": (240, 180, 110), "LENTE": (170, 150, 255)}
NOME = {"TIC": "TIC", "FIAMMETTA": "FIAMMETTA", "OMBRELLO": "SIG. OMBRELLO", "PIUMA": "SIG.RA PIUMA",
        "TOMO": "PROF. TOMO", "MESTOLO": "CHEF MESTOLO", "FONO": "MAESTRO FONÒ", "LENTE": "ASTRONOMA LENTE"}
TESTA = {"TIC": 455, "FIAMMETTA": 235, "OMBRELLO": 500, "PIUMA": 320, "TOMO": 410, "MESTOLO": 445, "BORTOLO": 160,
         "FONO": 300, "LENTE": 540}
V = S.VagoneRistorante
TAV = V.TAVOLI
COPIONE = "copione_pilota2.json"
BORT = 1960
TITOLO_ESTERNO = True
GANCIO_ESTERNO = False

# ------------------------------------------------------------------ regia
SCALETTA = [
    {"scena": "freddo", "pausa": 3.8, "sfx": [(0.2, "battito", 0.9), (1.1, "battito", 0.9), (3.3, "clac", 1.0), (3.3, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "p01"},
    {"pausa": 0.3},
    {"id": "p02"},
    {"pausa": 0.6},
    {"scena": "ristorante", "pausa": 1.2, "ora": "23:54", "sfx": [(0.0, "porta", 0.5)],
     "set": {"TIC": {"x": 40, "va": 400, "espr": "neutro", "braccia": "giu"}},
     "cam": {"chi": ["TIC"], "z": 1.25, "taglio": True, "dx": 260}},
    {"id": "p03", "set": {"TIC": {"espr": "felice", "braccia": "punzona", "a": "OMBRELLO"}, "OMBRELLO": {"braccia": "biglietto"}},
     "cam": {"chi": ["TIC", "OMBRELLO"], "z": 1.3}, "sfx": [(0.9, "clac", 0.8)]},
    {"id": "p04", "set": {"OMBRELLO": {"espr": "preoccupato", "braccia": "giu", "a": "TIC", "sguardo": (-0.8, 0.3)}, "TIC": {"espr": "sorpreso", "biglietto": True}},
     "cam": {"chi": ["OMBRELLO"], "z": 1.8}},
    {"id": "p05", "set": {"TIC": {"espr": "felice", "braccia": "fianchi", "biglietto": False}, "OMBRELLO": {"espr": "preoccupato"}},
     "cam": {"chi": ["TIC", "OMBRELLO"], "z": 1.45}},
    {"id": "p06", "set": {"TIC": {"braccia": "giu", "espr": "neutro", "a": "FONO"}, "FONO": {"espr": "felice", "braccia": "alza"}},
     "cam": {"chi": ["FONO"], "z": 1.7}, "dopo": {1.6: {"FONO": {"braccia": "giu"}}}},
    {"id": "p07", "set": {"LENTE": {"espr": "preoccupato", "braccia": "pensa", "sguardo": (0.3, -0.9)}, "TIC": {"va": 1330, "a": "LENTE"}},
     "cam": {"chi": ["LENTE"], "z": 1.8, "z_fine": 2.2}},
    {"id": "p08", "set": {"TIC": {"espr": "neutro", "braccia": "fianchi", "a": None}, "LENTE": {"sguardo": (-0.8, 0), "braccia": "giu"}, "PIUMA": {"espr": "preoccupato"}},
     "cam": {"chi": ["TIC"], "z": 1.8}},
    {"pausa": 0.2},
    {"id": "p09", "set": {"TOMO": {"espr": "sospettoso", "a": "TIC", "palpebre": 0.3}},
     "cam": {"chi": ["TOMO"], "z": 1.6, "z_fine": 2.3}},
    {"id": "p10", "ora": "23:58", "set": {"MESTOLO": {"espr": "arrabbiato", "braccia": "mescola"}, "TIC": {"espr": "sorpreso"}},
     "cam": {"chi": ["MESTOLO"], "z": 1.6}, "dopo": {2.2: {"MESTOLO": {"braccia": "alza"}}}},
    {"pausa": 0.7, "set": {"TIC": {"va": 1720, "espr": "neutro", "braccia": "giu"}, "MESTOLO": {"braccia": "mescola"}},
     "cam": {"chi": ["TIC", "BORTOLO"], "z": 1.4}},
    {"id": "p11", "sfx": [(0.0, "pop", 0.6)],
     "set": {"FIAMMETTA": {"visibile": True, "salto": (BORT, 1890, 0.55), "espr": "felice", "braccia": "saluta", "a": "TIC"},
             "BORTOLO": {"apri": 26}, "TIC": {"espr": "sorpreso", "a": "FIAMMETTA"}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.55}},
    {"id": "p12", "set": {"TIC": {"espr": "sospettoso", "braccia": "fianchi"}, "BORTOLO": {"apri": 0}, "FIAMMETTA": {"braccia": "giu"}}},
    {"pausa": 0.2},
    {"id": "p13", "set": {"FIAMMETTA": {"espr": "felice", "braccia": "alza", "salto": (1890, 1890, 0.4)}}},
    {"id": "p14", "set": {"TIC": {"espr": "arrabbiato", "braccia": "indica", "verso": -1, "a": None}, "FIAMMETTA": {"braccia": "fianchi", "espr": "sospettoso"}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.7}},
    {"id": "p15", "set": {"FIAMMETTA": {"espr": "felice", "braccia": "fianchi"}, "TIC": {"espr": "preoccupato", "braccia": "giu", "a": "FIAMMETTA"}}},
    {"pausa": 2.6, "ora": "23:59", "sfx": [(0.0, "tictac", 1.0)],
     "set": {"TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte"}, "FIAMMETTA": {"espr": "preoccupato"}, "FONO": {"suona": False}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 2.4, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0), (1.6, "battito", 0.9)],
     "set": {"TIC": {"x": 1700, "va": 1700, "espr": "spaventato", "braccia": "difesa", "verso": 1, "a": None, "lancette": None},
             "FIAMMETTA": {"x": 1880, "va": 1880, "espr": "spaventato", "braccia": "lanterna", "verso": -1, "sguardo": (0.8, -0.3)}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.25, "taglio": True, "dx": -250}, "ombra": True},
    {"id": "p16", "set": {"OMBRELLO": {"espr": "spaventato", "braccia": "alza", "a": None, "sguardo": (0, 0)}},
     "cam": {"chi": ["OMBRELLO"], "z": 1.9, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.05, "clac", 1.0), (0.3, "battito", 0.9)], "set": {"OMBRELLO": {"visibile": False}},
     "cam": {"chi": ["OMBRELLO"], "z": 1.9}},
    {"id": "p17", "set": {"FIAMMETTA": {"espr": "spaventato", "braccia": "lanterna", "a": "TIC"}, "TIC": {"espr": "spaventato", "a": "FIAMMETTA"}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.75, "taglio": True}},
    {"pausa": 0.4},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5)],
     "set": {"TIC": {"x": 330, "va": 330, "espr": "sorpreso", "braccia": "giu", "verso": 1, "a": "OMBRELLO"},
             "FIAMMETTA": {"x": 900, "va": 900, "espr": "spaventato", "braccia": "giu", "verso": -1, "a": "OMBRELLO", "sguardo": None},
             "PIUMA": {"espr": "spaventato", "a": "OMBRELLO"}, "TOMO": {"espr": "sospettoso", "a": None, "palpebre": 0},
             "MESTOLO": {"espr": "sorpreso", "braccia": "giu", "a": "OMBRELLO"}, "FONO": {"espr": "spaventato", "a": "OMBRELLO"},
             "LENTE": {"espr": "sorpreso", "a": "OMBRELLO"}},
     "cam": {"punto": (640, 1100), "z": 1.2, "taglio": True}},
    {"id": "p18", "set": {"TIC": {"espr": "spaventato", "braccia": "alza"}}, "cam": {"chi": ["TIC", "OMBRELLO"], "z": 1.4}},
    {"id": "p19", "set": {"FIAMMETTA": {"espr": "sorpreso", "braccia": "indica", "va": 820}}, "cam": {"punto": (TAV["A"], 1200), "z": 2.2}},
    {"scena": "biglietto", "pausa": 0.5, "sfx": [(0.0, "colpo", 0.6)]},
    {"id": "p20", "sfx": [(0.9, "timbro", 1.0)]},
    {"pausa": 3.2},
    {"scena": "luce", "id": "p21", "set": {"FIAMMETTA": {"x": 640, "va": 640, "espr": "preoccupato", "braccia": "lanterna", "verso": -1, "a": None, "sguardo": (0.6, -0.8)},
                                           "TIC": {"espr": "preoccupato", "braccia": "giu", "a": "FIAMMETTA"}},
     "cam": {"chi": ["FIAMMETTA"], "z": 1.6, "taglio": True}},
    {"scena": "finestrino", "pausa": 3.0, "sfx": [(0.6, "colpo", 1.0)]},
    {"id": "p22"},
    {"pausa": 0.6},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "p23"},
    {"pausa": 7.0},
]

INIZIALE = {
    "TIC": {"x": 40, "y": V.CORRIDOIO, "scala": 1.1, "strato": "davanti"},
    "OMBRELLO": {"x": TAV["A"], "y": V.SEDUTI, "scala": 0.92, "seduto": True, "strato": "dietro"},
    "PIUMA": {"x": TAV["B"], "y": V.SEDUTI, "scala": 0.92, "seduto": True, "braccia": "tazza", "strato": "dietro"},
    "TOMO": {"x": TAV["C"], "y": V.SEDUTI, "scala": 0.92, "seduto": True, "braccia": "libro", "strato": "dietro"},
    "MESTOLO": {"x": V.BANCONE - 160, "y": 1450, "scala": 0.95, "braccia": "mescola", "strato": "dietro"},
    "FONO": {"x": 965, "y": 1660, "scala": 0.82, "strato": "medio", "suona": True},
    "LENTE": {"x": 1610, "y": 1660, "scala": 0.82, "strato": "medio", "sguardo": (0.3, -0.9)},
    "BORTOLO": {"x": BORT, "y": 1712, "scala": 0.92, "strato": "medio"},
    "FIAMMETTA": {"x": BORT, "y": V.CORRIDOIO, "scala": 1.05, "strato": "davanti", "visibile": False, "verso": -1},
}
DISEGNO = {"TIC": P.tic, "FIAMMETTA": P.fiammetta, "OMBRELLO": P.ombrello, "MESTOLO": P.mestolo,
           "PIUMA": P.piuma, "TOMO": P.tomo, "BORTOLO": P.bortolo, "FONO": P.fono, "LENTE": P.lente}
FERMI = ("OMBRELLO", "PIUMA", "TOMO", "MESTOLO", "BORTOLO", "FONO", "LENTE")


# ------------------------------------------------------------------ voci e tempi
_CACHE_VOCI = {}
TEMPO = {}  # personaggi che parlano troppo piano: velocita' della voce (1.0 = invariata)


def tempo(a, k):
    """Accelera una voce senza cambiarne il tono (atempo di ffmpeg)."""
    if abs(k - 1.0) < 1e-3:
        return a
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", f"atempo={k}", "-f", "f32le", "-"], input=np.asarray(a, np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def carica_voci(copione, cartella):
    """Voci di un copione: le battute nuove dalla sua cartella, quelle con "riusa" da un altro copione."""
    voci = {}
    for chi in copione["cast"]:
        bs = [b for b in copione["battute"] if b["chi"] == chi and not b.get("riusa")]
        if not bs:
            continue
        path = os.path.join(cartella, f"{chi}.wav")
        if os.path.exists(path):
            a = read_wav(open(path, "rb").read(), trim=False)
            for b, p in zip(bs, dividi.pezzi(a, [b["testo"] for b in bs])):
                voci[b["id"]] = tempo(p, TEMPO.get(chi, 1.0))
        else:
            print(f"Manca la voce di {chi}: uso il silenzio")
            for b in bs:
                voci[b["id"]] = np.zeros(int(0.065 * len(b["testo"]) * SR), dtype=np.float32)
    for b in copione["battute"]:
        if b.get("riusa"):
            nome, bid = b["riusa"].split(":")
            if nome not in _CACHE_VOCI:
                c2 = json.load(open(os.path.join(HERE, f"copione_{nome}.json"), encoding="utf-8"))
                _CACHE_VOCI[nome] = carica_voci(c2, os.path.join(HERE, f"voci_{nome}"))
            voci[b["id"]] = _CACHE_VOCI[nome][bid]
    return voci


def timeline(copione, voci):
    battute = {b["id"]: b for b in copione["battute"]}
    t, scena, items = 0.0, None, []
    for it in SCALETTA:
        scena = it.get("scena", scena)
        if "id" in it:
            a = voci[it["id"]]
            dur = len(a) / SR
        else:
            a, dur = None, it["pausa"]
        x = dict(it, scena=scena, start=t, end=t + dur)
        if "id" in it:
            b = battute[it["id"]]
            x["chi"], x["testo"], x["audio"] = b["chi"], b["testo"], a
            hop = SR // FPS
            env = np.array([np.abs(a[i:i + hop]).mean() for i in range(0, len(a), hop)])
            x["env"] = env / (np.percentile(env, 95) or 1)
            words = b["testo"].split()
            wts = np.array([len(w) + 2 for w in words], float)
            cum = np.concatenate([[0], np.cumsum(wts)])[:-1] / wts.sum()
            voiced = x["env"] > 0.15
            vc = np.cumsum(voiced) / max(1, voiced.sum())
            x["parole"] = [(w, t + min(int(np.searchsorted(vc, c + 1e-9)), len(vc) - 1) / FPS) for w, c in zip(words, cum)]
        items.append(x)
        t += dur
    return items, t


# ------------------------------------------------------------------ simulazione (stato per ogni fotogramma)
def faccia(st, chi):
    a = st[chi]
    return a["x"], a["y"] - TESTA[chi] * a["scala"]


def cam_target(spec, st):
    z = spec.get("z", 1.3)
    if "punto" in spec:
        fx, fy = spec["punto"]
    else:
        pts = [faccia(st, c) for c in spec["chi"]]
        fx = sum(p[0] for p in pts) / len(pts) + spec.get("dx", 0)
        fy = sum(p[1] for p in pts) / len(pts)
    ch = H / z
    return fx, fy + ch * 0.1, z


def simula(items, total):
    st = {k: dict(v) for k, v in INIZIALE.items()}
    for a in st.values():
        a.setdefault("va", a["x"]); a.setdefault("verso", 1); a.setdefault("visibile", True)
        a.setdefault("espr", "neutro"); a.setdefault("braccia", "giu"); a["fase"] = None
    rng = random.Random(5)
    ammicca = {k: sorted(rng.uniform(0, total) for _ in range(int(total / 3))) for k in st}
    cam = [540.0, 1100.0, 1.3]
    cam_t = None
    frames = []
    idx = -1
    applied_after = set()
    nf = int(total * FPS)
    for fi in range(nf):
        t = fi / FPS
        while idx + 1 < len(items) and items[idx + 1]["start"] <= t:
            idx += 1
            it = items[idx]
            for chi, ch in it.get("set", {}).items():
                st[chi].update(ch)
                if "salto" in ch:
                    st[chi]["salto_t0"] = t
                if "x" in ch:
                    st[chi]["va"] = ch.get("va", ch["x"])
            if "cam" in it:
                cam_t = dict(it["cam"])
                cam_t["t0"], cam_t["t1"] = it["start"], it["end"]
                if it["cam"].get("taglio"):
                    tx, ty, tz = cam_target(cam_t, st)
                    cam = [tx, ty, tz]
        it = items[idx]
        for k, ch in it.get("dopo", {}).items():
            if t - it["start"] >= k and (idx, k) not in applied_after:
                applied_after.add((idx, k))
                for chi, c in ch.items():
                    st[chi].update(c)
        parla = it.get("chi")
        # movimento degli attori
        for chi, a in st.items():
            if "salto_t0" in a:
                x0, x1, d = a["salto"]
                k = (t - a["salto_t0"]) / d
                if k >= 1:
                    a["x"] = a["va"] = x1
                    a["hop"] = 0
                    del a["salto_t0"]
                else:
                    a["x"] = x0 + (x1 - x0) * k
                    a["hop"] = 240 * math.sin(math.pi * k) if x0 != x1 else 90 * math.sin(math.pi * k)
            dx = a["va"] - a["x"]
            if abs(dx) > 2:
                step = math.copysign(min(abs(dx), 300 * a["scala"] / FPS), dx)
                a["x"] += step
                a["fase"] = (a["fase"] or 0) + abs(step) / (52 * a["scala"])
                a["verso"] = 1 if dx > 0 else -1
                a["moving"] = True
            else:
                a["fase"] = None
                a["moving"] = False
        # telecamera
        if cam_t:
            tx, ty, tz = cam_target(cam_t, st)
            if "z_fine" in cam_t:
                k = min(1, max(0, (t - cam_t["t0"]) / max(0.1, cam_t["t1"] - cam_t["t0"])))
                tz = cam_t["z"] + (cam_t["z_fine"] - cam_t["z"]) * k
            for i, v in enumerate((tx, ty, tz)):
                cam[i] += (v - cam[i]) * (0.09 if i < 2 else 0.07)
        # pose
        pose = {}
        for chi, a in st.items():
            if not a["visibile"]:
                continue
            p = {"t": t + hash(chi) % 7, "espr": a["espr"], "braccia": a["braccia"], "verso": a["verso"],
                 "seduto": a.get("seduto"), "palpebre": a.get("palpebre", 0)}
            if a["fase"] is not None:
                p["cammina"] = a["fase"]
            if a.get("biglietto"):
                p["biglietto"] = True
            if chi == "BORTOLO":
                p["apri"] = a.get("apri", 0)
            if chi == "FONO":
                p["suona"] = a.get("suona", True)
            p["salto"] = a.get("hop", 0)
            p["ammicca"] = any(b <= t < b + 0.13 for b in ammicca[chi])
            if isinstance(a.get("lancette"), tuple):
                p["lancette"] = a["lancette"]
            elif a.get("lancette") == "mezzanotte":
                k = min(1, (t - it["start"]) / 2.0)
                p["lancette"] = (345 + 15 * k, 330 + 30 * k)
            # sguardo: verso chi parla, o verso chi si rivolge
            target = None
            if parla and parla != chi and parla in st:
                target = parla
            elif parla == chi and a.get("a"):
                target = a["a"]
            elif a.get("a"):
                target = a["a"]
            if a.get("sguardo") is not None:
                p["sguardo"] = a["sguardo"]
            elif target:
                dxs = st[target]["x"] - a["x"]
                p["sguardo"] = (0.8 * (1 if dxs * a["verso"] > 0 else -1), -0.1)
                if not a["moving"] and chi not in FERMI and a.get("verso_fisso") is None and "verso" not in it.get("set", {}).get(chi, {}):
                    a["verso"] = 1 if dxs > 0 else -1
                    p["verso"] = a["verso"]
            else:
                p["sguardo"] = (0.15 * math.sin(t * 0.7 + len(chi)), 0)
            if parla == chi and "env" in it:
                k = int((t - it["start"]) * FPS)
                env = it["env"]
                p["bocca"] = float(np.clip(env[min(k, len(env) - 1)] * 0.85, 0, 1)) if k < len(env) else 0
                p["inclina"] = 3 * math.sin(t * 5)
            pose[chi] = (a["x"], a["y"], a["scala"], a["strato"], p)
        frames.append({"t": t, "idx": idx, "cam": tuple(cam), "pose": pose})
    return frames


# ------------------------------------------------------------------ grafica condivisa
def font(path, size):
    return ImageFont.truetype(path, size)


def vignetta(forza=0.55):
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H * 0.5) / (H * 0.62)) ** 2)
    a = np.clip((r - 0.6) * 1.4, 0, 1) * 255 * forza
    img = np.zeros((H, W, 4), np.uint8)
    img[..., 3] = a.astype(np.uint8)
    return Image.fromarray(img)


class Risorse:
    def __init__(self):
        self.v = V()
        self.pa = S.Paesaggio(self.v.WW, self.v.HH)
        lay = []
        for layer, vel in self.pa.layers:
            wide = Image.new("RGBA", (layer.width * 3, layer.height))
            for k in range(3):
                wide.paste(layer, (k * layer.width, 0))
            lay.append((wide, layer.width, vel))
        self.pa_wide = lay
        self.vig = vignetta()
        self.glow_f = S.glow(520, (255, 190, 110), 1.0)
        self.ext_sky = S.cielo(W, 2600, 11, luna=(720, 420, 130))
        self.ext_m1 = S.montagne(2400, 2600, 1500, 560, (48, 40, 92, 255), 21, neve=True)
        self.ext_m2 = S.montagne(2400, 2600, 1750, 300, (32, 28, 66, 255), 22, n=9)
        self.viad = S.viadotto(2400, 0, 900)
        self.gal, self.gal_targa = S.galleria()
        d = ImageDraw.Draw(self.gal)
        d.text((self.gal_targa[0], self.gal_targa[1]), "GALLERIA DEL SILENZIO", font=font(F_TYPE, 33), fill=INK, anchor="mm")
        self.coda = self._coda()
        self.biglietto = self._biglietto()

    def _coda(self):
        """Il retro dell'ultimo vagone che entra in galleria."""
        im = Image.new("RGBA", (700, 760), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([40, 60, 660, 640], 50, fill=(34, 30, 56, 255), outline=INK, width=10)
        d.rounded_rectangle([20, 30, 680, 120], 40, fill=(20, 18, 34, 255), outline=INK, width=10)
        d.rounded_rectangle([250, 170, 450, 400], 20, fill=(255, 206, 110, 255), outline=INK, width=8)
        for x in (110, 590):
            d.ellipse([x - 40, 470, x + 40, 550], fill=(255, 40, 40, 255), outline=INK, width=8)
        d.rectangle([60, 640, 640, 700], fill=(20, 18, 34, 255))
        for x in (150, 550):
            d.ellipse([x - 60, 640, x + 60, 760], fill=(20, 18, 34, 255), outline=INK, width=8)
        return im

    def _biglietto(self):
        bg = Image.new("RGB", (W, H), (236, 232, 222))
        d = ImageDraw.Draw(bg)
        for y in range(0, H, 60):
            d.line([0, y, W, y], fill=(226, 222, 210), width=3)
        rng = random.Random(3)
        for _ in range(26):
            x, y, r = rng.randrange(W), rng.randrange(H), rng.randint(8, 22)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(206, 214, 226), outline=(180, 190, 206), width=3)
        tk = Image.new("RGBA", (860, 470), (0, 0, 0, 0))
        td = ImageDraw.Draw(tk)
        td.rounded_rectangle([0, 0, 859, 469], 26, fill=(244, 230, 186, 255), outline=INK, width=8)
        td.rounded_rectangle([24, 24, 835, 445], 18, outline=(170, 60, 50, 255), width=4)
        td.text((430, 100), "NOTTURNO 77", font=font(F_TIT, 92), fill=(120, 30, 40), anchor="mm")
        td.text((430, 185), "CORSA UNICA  ·  DESTINAZIONE FONDOVALLE", font=font(F_TYPE, 34), fill=INK, anchor="mm")
        td.text((70, 260), "Passeggero:  " + EP["bigl_nome"], font=font(F_TYPE, 40), fill=INK)
        td.text((70, 320), "Vagone:  " + EP["bigl_posto"], font=font(F_TYPE, 40), fill=INK)
        td.text((70, 380), "Valido per una sola notte", font=font(F_TYPE, 32), fill=(120, 100, 80))
        hole = (220, 214, 200, 255)
        for x in (650, 720):
            td.ellipse([x - 16, 270 - 16, x + 16, 270 + 16], fill=hole, outline=(120, 100, 80, 255), width=3)
        cx, cy, R, r = 720, 370, 58, 24
        star = []
        for i in range(10):
            a = math.radians(-90 + 36 * i)
            rr = R if i % 2 == 0 else r
            star.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        if EP.get("mezza"):
            # punzonatura lasciata a metà: metà buco, metà solo il segno del punzone
            td.polygon(star, outline=(150, 130, 110, 255), width=3)
            st = Image.new("RGBA", tk.size, (0, 0, 0, 0))
            ImageDraw.Draw(st).polygon(star, fill=(30, 24, 40, 255), outline=(120, 100, 80, 255), width=4)
            st.paste((0, 0, 0, 0), (cx, 0, tk.width, tk.height))
            tk.alpha_composite(st)
        else:
            td.polygon(star, fill=(30, 24, 40, 255), outline=(120, 100, 80, 255), width=4)
        tk = tk.rotate(-7, resample=Image.BICUBIC, expand=True)
        sh = Image.new("RGBA", tk.size, (0, 0, 0, 0))
        sh.putalpha(tk.getchannel("A").point(lambda v: v * 0.35))
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        base = bg.convert("RGBA")
        base.alpha_composite(sh, ((W - tk.width) // 2 + 20, 700 + 30))
        base.alpha_composite(tk, ((W - tk.width) // 2, 700))
        return base


R = None


def risorse():
    global R
    if R is None:
        R = Risorse()
    return R


def testo_ombra(d, xy, txt, f, fill, anchor="mm", stroke=8, sc=INK):
    d.text(xy, txt, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sc)


# ------------------------------------------------------------------ scene
def vagone(fr, t, buio=0.0, luce_f=None, extra=None, lampade=True):
    r = risorse()
    v = r.v
    cx, cy, z = fr["cam"]
    cx += 5 * math.sin(t * 1.1)
    cy += 6 * math.sin(t * 2.3)
    cw, ch = W / z, H / z
    x0 = min(max(0, cx - cw / 2), v.WW - cw)
    y0 = min(max(0, cy - ch / 2), v.HH - ch)
    bx0, by0 = int(math.floor(x0)), int(math.floor(y0))
    bx1, by1 = min(v.WW, int(math.ceil(x0 + cw)) + 1), min(v.HH, int(math.ceil(y0 + ch)) + 1)
    box = (bx0, by0, bx1, by1)
    reg = r.pa.sky.crop(box)
    for wide, lw, vel in r.pa_wide:
        off = int(t * vel) % lw
        reg.alpha_composite(wide.crop((bx0 + off, by0, bx1 + off, by1)))
    reg.alpha_composite(v.parete.crop(box))
    for i, lx in enumerate(v.LAMPADE):
        if lampade and bx0 - 150 < lx < bx1 + 150:
            ang = 4 * math.sin(t * 1.7 + i * 0.6)
            lamp = v.lampada.rotate(ang, resample=Image.BICUBIC, center=(100, 0))
            reg.alpha_composite(lamp, (lx - 100 - bx0, 240 - by0)) if 240 - by0 > -420 else None
    ext = (x0 - bx0, y0 - by0, x0 - bx0 + cw, y0 - by0 + ch)
    frame = reg.transform((W, H), Image.EXTENT, ext, Image.BILINEAR)

    def disegna(strati):
        for chi, (x, y, sc, strato, p) in fr["pose"].items():
            if strato not in strati:
                continue
            sx, sy = (x - x0) * z, (y - y0) * z
            if sx < -500 * z or sx > W + 500 * z:
                continue
            pp = dict(p, scala=sc * z)
            im, (fx, fy) = DISEGNO[chi](pp)
            hop = p.get("salto", 0) * z
            if strato == "davanti":
                sh = Image.new("RGBA", (int(170 * sc * z), int(34 * sc * z)), (0, 0, 0, 0))
                ImageDraw.Draw(sh).ellipse([0, 0, sh.width - 1, sh.height - 1], fill=(0, 0, 0, 80))
                frame.alpha_composite(sh, (int(sx - sh.width / 2), int(sy - sh.height / 2)))
            frame.alpha_composite(im, (int(sx - fx), int(sy - fy - hop)))

    disegna(("dietro",))
    if extra:
        extra(frame, x0, y0, z, "tavolo")
    pp = v.primo_piano.crop(box).transform((W, H), Image.EXTENT, ext, Image.BILINEAR)
    frame.alpha_composite(pp)
    disegna(("medio",))
    disegna(("davanti",))
    if buio > 0:
        amb = int(255 * (1 - buio))
        light = Image.new("RGB", (W, H), (int(amb * 0.55), int(amb * 0.6), amb))
        if luce_f is not None and "FIAMMETTA" in fr["pose"]:
            x, y, sc, _, p = fr["pose"]["FIAMMETTA"]
            gx, gy = (x - x0) * z, (y - 230 * sc - y0 - p.get("salto", 0)) * z
            k = luce_f * (1 + 0.06 * math.sin(t * 23) + 0.04 * math.sin(t * 37))
            size = int(1040 * z * k * 0.75)
            g = r.glow_f.resize((size, size), Image.BILINEAR)
            gl = Image.new("RGB", (W, H), (0, 0, 0))
            gl.paste(g.convert("RGB"), (int(gx - size / 2), int(gy - size / 2)), g)
            light = ImageChops.lighter(light, gl)
        frame = ImageChops.multiply(frame.convert("RGB"), light).convert("RGBA")
    frame.alpha_composite(r.vig)
    return frame


def scena_esterno(t, dur):
    r = risorse()
    k = min(1, t / max(1, dur - 1.5))
    k = k * k * (3 - 2 * k)
    pan = 680 * k
    f = Image.new("RGBA", (W, H))
    f.paste(r.ext_sky.crop((0, int(pan * 0.35), W, int(pan * 0.35) + H)), (0, 0))
    m1off = int(t * 12) % 2400
    f.alpha_composite(r.ext_m1.crop((m1off, int(pan * 0.6), m1off + W, int(pan * 0.6) + H)) if m1off + W <= 2400 else r.ext_m1.crop((0, int(pan * 0.6), W, int(pan * 0.6) + H)))
    f.alpha_composite(r.ext_m2.crop((0, int(pan * 0.8), W, int(pan * 0.8) + H)))
    vy = 1980 - int(pan)
    f.alpha_composite(r.viad.crop((300, 0, 300 + W, 900)), (0, vy))
    # treno che attraversa il viadotto
    tr, cam, fanale = S.treno_sagoma(4, t, 1.0)
    s = 0.62
    tr = tr.resize((int(tr.width * s), int(tr.height * s)), Image.BILINEAR)
    tx = int(-1500 + 105 * t)
    ty = vy - tr.height + 8
    # fumo
    fumo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fumo)
    for i in range(30):
        age = (t * 4 - i) / 4
        if age < 0 or age > 4.5:
            continue
        birth = t - age
        bx = -1500 + 105 * birth + cam[0] * s
        px = bx - 30 * age
        py = ty + cam[1] * s - 90 * age - 20 * age * age
        rr = 22 + 24 * age
        a = int(95 * max(0, 1 - age / 4.5))
        fd.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(150, 146, 176, a))
    f.alpha_composite(fumo)
    # fascio del fanale
    beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hx, hy = tx + fanale[0] * s, ty + fanale[1] * s
    ImageDraw.Draw(beam).polygon([(hx, hy - 10), (hx + 700, hy - 120), (hx + 700, hy + 140), (hx, hy + 10)], fill=(255, 240, 180, 60))
    f.alpha_composite(beam.filter(ImageFilter.GaussianBlur(12)))
    f.alpha_composite(tr, (tx, ty))
    # nebbia nella valle
    neb = Image.new("RGBA", (W, 500), (0, 0, 0, 0))
    a = np.zeros((500, W, 4), np.uint8)
    a[..., :3] = (120, 110, 160)
    a[..., 3] = (np.linspace(0, 120, 500)[:, None] * np.ones((1, W))).astype(np.uint8)
    f.alpha_composite(Image.fromarray(a), (0, H - 500))
    f.alpha_composite(r.vig)
    # titolo e gancio
    d = ImageDraw.Draw(f)
    al = min(1, t / 0.8) * (1 - min(1, max(0, (t - 5.2) / 0.8)))
    if al > 0 and TITOLO_ESTERNO:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        testo_ombra(od, (W // 2, 520), "L'ULTIMO TRENO", font(F_TIT, 118), (250, 232, 190), stroke=10)
        testo_ombra(od, (W // 2, 650), "PER FONDOVALLE", font(F_TIT, 118), (250, 232, 190), stroke=10)
        testo_ombra(od, (W // 2, 400), EP["stagione"], font(F_TYPE, 50), (255, 255, 255), stroke=6)
        testo_ombra(od, (W // 2, 770), EP["titolo"], font(F_TYPE, 44), (255, 200, 110), stroke=6)
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * al)))
        f.alpha_composite(ov)
    if 6.2 < t < 11.6:
        a3 = min(1, (t - 6.2) / 0.4) * min(1, (11.6 - t) / 0.4)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.rounded_rectangle([90, 380, W - 90, 760], 40, fill=(20, 14, 34, 225), outline=(255, 206, 90), width=8)
        testo_ombra(od, (W // 2, 455), "ATTENZIONE!", font(F_TIT, 84), (255, 206, 90), stroke=8)
        testo_ombra(od, (W // 2, 560), "In questo episodio è nascosto", font(F_SUB, 54), (255, 255, 255), stroke=6)
        testo_ombra(od, (W // 2, 630), "un INDIZIO.", font(F_SUB, 54), (255, 255, 255), stroke=6)
        testo_ombra(od, (W // 2, 700), "Guarda bene ogni dettaglio!", font(F_SUB, 50), (255, 230, 170), stroke=6)
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * a3)))
        f.alpha_composite(ov)
    gancio = "Ogni notte, a mezzanotte, sparisce un passeggero."
    if GANCIO_ESTERNO and 1.0 < t < 6.0:
        n = int(min(len(gancio), (t - 1.0) * 26))
        a2 = 1 - max(0, (t - 5.4) / 0.6)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        righe = ["Ogni notte, a mezzanotte,", "sparisce un passeggero."]
        shown = gancio[:n]
        y = 900
        for rg in righe:
            part = shown[:len(rg)]
            shown = shown[len(rg) + 1:]
            testo_ombra(od, (W // 2, y), part, font(F_TYPE, 54), (255, 255, 255), stroke=6)
            y += 74
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * a2)))
        f.alpha_composite(ov)
    return f


def scena_galleria(t, dur):
    r = risorse()
    f = r.gal.copy()
    k = min(1, t / (dur * 0.8))
    s = 1.5 * (1 - k) ** 1.6 + 0.18
    coda = r.coda.resize((max(2, int(r.coda.width * s)), max(2, int(r.coda.height * s))), Image.BILINEAR)
    cx = 540 + (1 - k) * 60 * math.sin(t * 8)
    cy = 1380 + (1 - k) * 700
    if k < 0.97:
        f.alpha_composite(coda, (int(cx - coda.width / 2), int(cy - coda.height)))
    f.alpha_composite(r.vig)
    nero = max(0, (t - dur * 0.6) / (dur * 0.4))
    if nero > 0:
        f = Image.blend(f.convert("RGB"), Image.new("RGB", (W, H), (0, 0, 0)), min(1, nero)).convert("RGBA")
    return f


def scena_biglietto(t, dur_tot, t_timbro):
    r = risorse()
    z = 1 + 0.05 * t
    cw, ch = W / z, H / z
    f = r.biglietto.transform((W, H), Image.EXTENT, ((W - cw) / 2, (H - ch) / 2 + 60 * (z - 1), (W + cw) / 2, (H + ch) / 2 + 60 * (z - 1)), Image.BILINEAR)
    if t >= t_timbro:
        k = min(1, (t - t_timbro) / 0.18)
        sc = 2.2 - 1.2 * k
        st = Image.new("RGBA", (560, 170), (0, 0, 0, 0))
        sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([6, 6, 553, 163], 18, outline=(200, 30, 40, 255), width=12)
        sd.text((280, 88), EP["bigl_timbro"], font=font(F_TYPE, 96 if len(EP["bigl_timbro"]) < 10 else 64), fill=(200, 30, 40, 255), anchor="mm")
        st = st.resize((int(560 * sc), int(170 * sc)), Image.BILINEAR).rotate(12, expand=True, resample=Image.BICUBIC)
        st.putalpha(st.getchannel("A").point(lambda v: int(v * min(1, k * 1.5) * 0.92)))
        f.alpha_composite(st, (int(W / 2 - st.width / 2 - 170), int(1290 - st.height / 2)))
    if t >= t_timbro + 0.6:
        d = ImageDraw.Draw(f)
        al = min(1, (t - t_timbro - 0.6) / 0.4)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.rounded_rectangle([60, 250, W - 60, 520], 30, fill=(14, 10, 22, 235), outline=(214, 166, 62), width=6)
        od.text((W // 2, 310), EP["bigl_timbro"], font=font(F_TIT, 70), fill=(255, 206, 90), anchor="mm")
        od.text((W // 2, 395), EP["bigl_righe"][0], font=font(F_TYPE, 50), fill=(255, 255, 255), anchor="mm")
        od.text((W // 2, 460), EP["bigl_righe"][1], font=font(F_TYPE, 50), fill=(255, 255, 255), anchor="mm")
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * al)))
        f.alpha_composite(ov)
    f.alpha_composite(r.vig)
    return f


def finestrino(fr, t, dur):
    r = risorse()
    v = r.v
    fr = dict(fr)
    k = min(1, t / 1.2)
    k = k * k * (3 - 2 * k)
    wx, wy = v.FINESTRE[0], 620
    z = 1.6 + 1.1 * k
    fr["cam"] = (wx + (1 - k) * 200, wy + (1 - k) * 380, z)
    frame = vagone(fr, 60 + t, lampade=False)
    cx, cy, _ = fr["cam"]
    cw, ch = W / z, H / z
    x0 = min(max(0, cx - cw / 2), v.WW - cw)
    y0 = min(max(0, cy - ch / 2), v.HH - ch)
    # appannamento e scritta "UNO" tracciata da fuori
    fog = Image.new("L", (W, H), 0)
    fd = ImageDraw.Draw(fog)
    bx0, by0 = (wx - 170 - x0) * z, (380 - y0) * z
    bx1, by1 = (wx + 170 - x0) * z, (860 - y0) * z
    fd.rounded_rectangle([bx0, by0, bx1, by1], int(100 * z), fill=int(150 * min(1, t / 0.8)))
    rv = min(1, max(0, (t - 0.6) / 1.4))
    if rv > 0:
        txt = Image.new("L", (W, H), 0)
        td = ImageDraw.Draw(txt)
        td.text(((bx0 + bx1) / 2, (by0 + by1) / 2), EP["numero"], font=font(F_TIT, int(120 * z)), fill=255, anchor="mm")
        cut = Image.new("L", (W, H), 0)
        ImageDraw.Draw(cut).rectangle([0, 0, max(1, bx0 + (bx1 - bx0) * rv), H], fill=255)
        txt = ImageChops.multiply(txt, cut)
        fog = ImageChops.subtract(fog, txt)
        # gocce che colano dalle lettere
        dd = ImageDraw.Draw(fog)
        for i, gx in enumerate(np.linspace(bx0 + 90 * z, bx1 - 90 * z, 3)):
            if gx < bx0 + (bx1 - bx0) * rv:
                ln = min(1, max(0, t - 1.4 - i * 0.12)) * 120 * z
                dd.line([gx, (by0 + by1) / 2 + 50 * z, gx, (by0 + by1) / 2 + 50 * z + ln], fill=0, width=int(6 * z))
    white = Image.new("RGBA", (W, H), (214, 220, 236, 255))
    white.putalpha(fog.filter(ImageFilter.GaussianBlur(3)))
    frame.alpha_composite(white)
    return frame


def scena_finale(t, dur):
    r = risorse()
    f = S.grad(W, H, (8, 8, 24), (40, 22, 60)).convert("RGBA")
    tr, _, _ = S.treno_sagoma(4, t, 1.0)
    s = 0.4
    tr = tr.resize((int(tr.width * s), int(tr.height * s)), Image.BILINEAR)
    f.alpha_composite(tr, (int(-1300 + 260 * t), 1430))
    d = ImageDraw.Draw(f)
    d.rectangle([0, 1430 + tr.height - 6, W, 1430 + tr.height + 4], fill=(70, 56, 94, 255))
    a = min(1, t / 0.5)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    testo_ombra(od, (W // 2, 560), "CHI È STATO?", font(F_TIT, 140), (255, 206, 90), stroke=10)
    testo_ombra(od, (W // 2, 700), "Scrivilo nei commenti", font(F_SUB, 60), (255, 255, 255), stroke=7)
    if t > 1.2:
        testo_ombra(od, (W // 2, 930), "NOTTE 2  ·  IL VAGONE LETTO", font(F_TYPE, 58), (255, 200, 110), stroke=6)
        testo_ombra(od, (W // 2, 1010), "domani alle 13", font(F_TYPE, 50), (230, 230, 240), stroke=6)
    ov.putalpha(ov.getchannel("A").point(lambda v: int(v * a)))
    f.alpha_composite(ov)
    f.alpha_composite(r.vig)
    return f


# ------------------------------------------------------------------ apertura, sigla e missione
def silhouette(im, rim=(255, 200, 110)):
    a = im.getchannel("A")
    big = a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3))
    out = Image.new("RGBA", im.size, rim + (0,))
    out.putalpha(big)
    body = Image.new("RGBA", im.size, (8, 6, 14, 255))
    body.putalpha(a)
    out.alpha_composite(body)
    return out


_CARTE = {}
SIGLA = [("TIC", "il controllore", (38, 54, 118), False), ("FIAMMETTA", "la clandestina", (170, 70, 30), False),
         ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
         ("FONO", "Sente tutto.", (80, 50, 20), True), ("LENTE", "Guarda le stelle.", (30, 30, 90), True),
         ("BORTOLO", "Nessuno l'ha mai visto aperto.", (50, 40, 20), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True)]
SIGLA_T = 0.95   # secondi per carta
NOME["BORTOLO"] = "BORTOLO"
# testi che cambiano da un episodio all'altro (ep2.py li sovrascrive)
EP = {"stagione": "STAGIONE 1  ·  EPISODIO 1", "hud": "S1 · EP 1", "titolo": "NOTTE 1  ·  IL VAGONE RISTORANTE",
      "bigl_nome": "Sig. Ombrello", "bigl_posto": "Ristorante  ·  Posto 1", "bigl_timbro": "INDIZIO 1",
      "bigl_righe": ("Il biglietto è bucato a STELLA.", "Ma Tic non ha un punzone a stella!"),
      "numero": "UNO", "prossimo": "EPISODIO 2  ·  IL VAGONE LETTO", "bigl_xy": None}
STAGIONE = EP["stagione"]


def carta(i):
    if i in _CARTE:
        return _CARTE[i]
    chi, ruolo, col, sil = SIGLA[i]
    bg = S.grad(W, H, tuple(int(c * 0.35) for c in col), col).convert("RGBA")
    g = S.glow(700, (255, 230, 180), 0.35)
    bg.alpha_composite(g, (W // 2 - 700, 760 - 700))
    pose = {"t": 0.3, "espr": "felice" if not sil else "sospettoso", "braccia": "saluta" if chi in ("TIC", "FIAMMETTA") else
            {"MESTOLO": "mescola", "PIUMA": "tazza", "TOMO": "libro"}.get(chi, "giu"),
            "scala": 1.55 if chi != "BORTOLO" else 2.0, "apri": 20, "senza_formina": True}
    im, (fx, fy) = DISEGNO[chi](pose)
    bg.alpha_composite(im, (W // 2 - fx, 1420 - fy))
    d = ImageDraw.Draw(bg)
    if sil:
        testo_ombra(d, (W // 2, 400), "SOSPETTATO", font(F_TYPE, 70), (255, 206, 90), stroke=7)
        testo_ombra(d, (W // 2, 1560), NOME[chi], font(F_TIT, 104), (250, 232, 190), stroke=10)
        testo_ombra(d, (W // 2, 1680), ruolo, font(F_TYPE, 54), (255, 255, 255), stroke=6)
    else:
        testo_ombra(d, (W // 2, 1560), NOME[chi], font(F_TIT, 120), (250, 232, 190), stroke=10)
        testo_ombra(d, (W // 2, 1680), ruolo, font(F_TYPE, 60), (255, 255, 255), stroke=6)
    _CARTE[i] = bg
    return bg


_LOGO = {}


def logo(buco):
    if buco in _LOGO:
        return _LOGO[buco]
    f = S.cielo(W, H, 31, luna=(800, 330, 90)).convert("RGBA")
    tk = Image.new("RGBA", (940, 640), (0, 0, 0, 0))
    td = ImageDraw.Draw(tk)
    td.rounded_rectangle([0, 0, 939, 639], 40, fill=(244, 230, 186, 255), outline=INK, width=10)
    td.rounded_rectangle([30, 30, 909, 609], 26, outline=(170, 60, 50, 255), width=6)
    td.text((470, 150), "L'ULTIMO TRENO", font=font(F_TIT, 104), fill=(120, 30, 40), anchor="mm")
    td.text((470, 270), "PER FONDOVALLE", font=font(F_TIT, 104), fill=(120, 30, 40), anchor="mm")
    td.text((470, 380), "NOTTURNO 77  ·  CORSA UNICA", font=font(F_TYPE, 44), fill=INK, anchor="mm")
    td.text((470, 470), "una serie a puntate", font=font(F_TYPE, 40), fill=(110, 90, 70), anchor="mm")
    if buco:
        cx, cy = 770, 520
        pts = [(cx + (56 if k % 2 == 0 else 23) * math.cos(math.radians(-90 + 36 * k)),
                cy + (56 if k % 2 == 0 else 23) * math.sin(math.radians(-90 + 36 * k))) for k in range(10)]
        td.polygon(pts, fill=(0, 0, 0, 0), outline=(120, 100, 80, 255))
    tk = tk.rotate(-5, resample=Image.BICUBIC, expand=True)
    f.alpha_composite(tk, ((W - tk.width) // 2, 640))
    if buco:
        g = S.glow(260, (255, 230, 150), 0.9)
        f.alpha_composite(g, (W // 2 + 290 - 260, 640 + 520 + 40 - 260))
    _LOGO[buco] = f
    return f


def scena_sigla(t, dur):
    n = len(SIGLA)
    tc = SIGLA_T
    if t < n * tc:
        i = int(t / tc)
        k = (t - i * tc) / tc
        im = carta(i)
        z = 1.0 + 0.05 * k
        cw, ch = W / z, H / z
        f = im.transform((W, H), Image.EXTENT, ((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2), Image.BILINEAR)
        if k < 0.1:
            f = Image.blend(Image.new("RGBA", (W, H), (255, 255, 255, 255)), f, k / 0.1)
        return f
    tl = t - n * tc
    f = logo(tl > 0.75).copy()
    d = ImageDraw.Draw(f)
    if tl > 1.0:
        testo_ombra(d, (W // 2, 1480), EP["stagione"], font(F_TYPE, 62), (255, 206, 90), stroke=7)
    if tl < 0.2:
        f = Image.blend(Image.new("RGBA", (W, H), (255, 255, 255, 255)), f, tl / 0.2)
    f.alpha_composite(risorse().vig)
    return f


def scena_freddo(fr, t, dur):
    fr = dict(fr)
    fr["pose"] = {"FIAMMETTA": (760 - 40 * t, V.CORRIDOIO, 1.05, "davanti",
                                {"t": t, "espr": "spaventato", "braccia": "lanterna", "verso": -1, "sguardo": (0.7, -0.4)})}
    fr["cam"] = (650 + 30 * t, 1180, 1.55 + 0.08 * t)
    f = vagone(fr, t, buio=0.9, luce_f=1.0, extra=biglietto_sul_tavolo)
    d = ImageDraw.Draw(f)
    testo_ombra(d, (W // 2, 300), EP["stagione"], font(F_TYPE, 46), (255, 206, 90), stroke=6)
    gancio = ["Ogni notte, a mezzanotte,", "sparisce un passeggero."]
    n = int(t * 24)
    y = 560
    for rg in gancio:
        testo_ombra(d, (W // 2, y), rg[:max(0, n)], font(F_TYPE, 64), (255, 255, 255), stroke=7)
        n -= len(rg)
        y += 90
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


_LINEUP = {}


def lineup():
    if "x" in _LINEUP:
        return _LINEUP["x"]
    im = Image.new("RGBA", (W, 560), (0, 0, 0, 0))
    sosp = ["MESTOLO", "PIUMA", "TOMO", "FONO", "LENTE", "BORTOLO"]
    for i, chi in enumerate(sosp):
        c, (fx, fy) = DISEGNO[chi]({"t": 0.5, "scala": 0.5 if chi != "BORTOLO" else 0.55, "apri": 20,
                                    "espr": "sospettoso", "senza_formina": True})
        x = 95 + i * 178
        im.alpha_composite(c, (x - fx, 420 - fy))
        d = ImageDraw.Draw(im)
        nome = NOME.get(chi, chi).replace("CHEF ", "").replace("SIG.RA ", "").replace("PROF. ", "").replace("MAESTRO ", "").replace("ASTRONOMA ", "")
        testo_ombra(d, (x, 470), nome, font(F_SUB, 30), (255, 255, 255), stroke=5)
        testo_ombra(d, (x, 60), "?", font(F_TIT, 70), (255, 206, 90), stroke=6)
    _LINEUP["x"] = im
    return im


def stella_icona(r, col=(255, 200, 60), spessore=None):
    """Stella dorata a contorno, come la formina nascosta e il buco nel biglietto."""
    k = 3
    im = Image.new("RGBA", (2 * r * k, 2 * r * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for q in range(10):
        a = -math.pi / 2 + q * math.pi / 5
        rr = (r - 6) * k if q % 2 == 0 else (r - 6) * k * 0.45
        pts.append((r * k + rr * math.cos(a), r * k + rr * math.sin(a)))
    d.polygon(pts, fill=(255, 236, 160, 60))
    d.line(pts + [pts[0]], fill=col + (255,), width=(spessore or max(6, r // 6)) * k, joint="curve")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


def scena_missione(t, dur):
    r = risorse()
    f = S.grad(W, H, (10, 8, 26), (46, 24, 66)).convert("RGBA")
    d = ImageDraw.Draw(f)
    pagina2 = t > dur - 6.2
    if not pagina2:
        testo_ombra(d, (W // 2, 230), "LA TUA MISSIONE", font(F_TIT, 112), (255, 206, 90), stroke=10)
        testo_ombra(d, (W // 2, 350), EP.get("miss_titolo", "TROVA QUESTA STELLA DORATA"), font(F_SUB, 60), (255, 255, 255), stroke=7)
        rr = int(190 * (1 + 0.05 * math.sin(t * 5)) * min(1, 0.4 + t / 0.5))
        g = S.glow(360, (255, 210, 110), 0.55)
        f.alpha_composite(g, (W // 2 - 360, 650 - 360))
        f.alpha_composite(EP.get("miss_icona", stella_icona)(rr), (W // 2 - rr, 650 - rr))
        d = ImageDraw.Draw(f)
        testo_ombra(d, (W // 2, 880), EP.get("miss_tag", "INDIZIO 2"), font(F_TYPE, 58), (255, 206, 90), stroke=6)
        box = [70, 950, W - 70, 1290]
        d.rounded_rectangle(box, 30, fill=(244, 230, 186), outline=(214, 166, 62), width=8)
        righe = EP.get("miss_righe") or [("È piccola, come quella del biglietto,", INK), ("ed è nascosta addosso a uno", INK),
                                          ("dei passeggeri del vagone.", INK), ("Su chi? Dove?", (170, 30, 40))]
        y = 1010
        for i, (rg, col) in enumerate(righe):
            if t > 0.4 + i * 0.4:
                d.text((W // 2, y), rg, font=font(F_TYPE, 44), fill=col, anchor="mm")
            y += 74
        if t > 2.2:
            pul = 1 + 0.05 * math.sin(t * 7)
            testo_ombra(d, (W // 2, 1400), EP.get("miss_nonvista", "NON L'HAI VISTA?"), font(F_SUB, 66), (255, 255, 255), stroke=7)
            testo_ombra(d, (W // 2, 1500), "RIGUARDA LA PUNTATA!", font(F_TIT, int(78 * pul)), (255, 90, 80), stroke=9)
        if t > 3.2:
            testo_ombra(d, (W // 2, 1630), EP.get("miss_commenti", "Scrivi nei commenti DOVE l'hai trovata"), font(F_SUB, 50), (255, 230, 170), stroke=6)
    else:
        tp = t - (dur - 6.2)
        testo_ombra(d, (W // 2, 220), "COME SI GIOCA", font(F_TIT, 110), (255, 206, 90), stroke=10)
        passi = [("1", "Ogni episodio nasconde", "un indizio."), ("2", "Trovalo e scrivi nei", "commenti dove l'hai visto."),
                 ("3", "Raccogli tutti gli indizi:", "a fine stagione scopri chi è!")]
        y = 360
        for i, (n, a1, a2) in enumerate(passi):
            if tp > 0.2 + i * 0.5:
                d.ellipse([90, y, 190, y + 100], fill=(255, 206, 90), outline=(120, 70, 20), width=6)
                d.text((140, y + 52), n, font=font(F_TIT, 64), fill=INK, anchor="mm")
                testo_ombra(d, (220, y + 22), a1, font(F_SUB, 52), (255, 255, 255), stroke=6, anchor="lm")
                testo_ombra(d, (220, y + 82), a2, font(F_SUB, 52), (255, 255, 255), stroke=6, anchor="lm")
            y += 170
        if tp > 1.8:
            testo_ombra(d, (W // 2, 930), "CHI È IL COLPEVOLE?", font(F_TIT, 84), (255, 206, 90), stroke=8)
            f.alpha_composite(lineup(), (0, 960))
            d = ImageDraw.Draw(f)
        if tp > 2.6:
            testo_ombra(d, (W // 2, 1580), EP["prossimo"], font(F_TYPE, 52), (255, 255, 255), stroke=6)
            testo_ombra(d, (W // 2, 1670), "DOMANI ALLE 13", font(F_TIT, 80), (255, 206, 90), stroke=8)
    f.alpha_composite(r.vig)
    return f


def ombra_sul_muro(frame, x0, y0, z, quando, t=0.0):
    """Nel buio un'ombra squadrata (come un libro con le gambe) attraversa la parete."""
    k = (t % 100)
    xs = 1250 + 520 * k
    lay = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    pts = [(xs - 80, 640), (xs - 66, 620), (xs + 66, 620), (xs + 80, 640), (xs + 80, 1010), (xs - 80, 1010)]
    leg = [(xs - 40, 1010), (xs - 20, 1010), (xs - 20 + 18 * math.sin(k * 9), 1180), (xs - 46 + 18 * math.sin(k * 9), 1180)]
    leg2 = [(xs + 20, 1010), (xs + 40, 1010), (xs + 46 - 18 * math.sin(k * 9), 1180), (xs + 20 - 18 * math.sin(k * 9), 1180)]
    for poly in (pts, leg, leg2):
        d.polygon([((px - x0) * z, (py - y0) * z) for px, py in poly], fill=(6, 4, 10, 215))
    frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5 * z)))



# ------------------------------------------------------------------ sovrimpressioni
def intestazione(f, ora, t, allarme=False):
    d = ImageDraw.Draw(f)
    d.rounded_rectangle([50, 170, 370, 250], 40, fill=(14, 10, 22, 200), outline=(214, 166, 62), width=5)
    d.text((210, 211), EP["hud"], font=font(F_TYPE, 46), fill=(250, 232, 190), anchor="mm")
    col = (255, 90, 80) if allarme and int(t * 4) % 2 == 0 else (250, 232, 190)
    d.rounded_rectangle([W - 330, 170, W - 50, 250], 40, fill=(14, 10, 22, 200), outline=(214, 166, 62), width=5)
    cx, cy = W - 280, 210
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(250, 244, 228), outline=(214, 166, 62), width=5)
    m = int(ora[-2:]) if ora[:2] == "23" else 0
    a = math.radians(m * 6)
    d.line([cx, cy, cx + 18 * math.sin(a), cy - 18 * math.cos(a)], fill=INK, width=4)
    d.line([cx, cy, cx, cy - 13], fill=INK, width=5)
    d.text((W - 170, 211), ora, font=font(F_TYPE, 50), fill=col, anchor="mm")


def sottotitoli(f, it, t):
    if "parole" not in it:
        return
    words = [w for w in it["parole"] if w[1] <= t + 0.05]
    if not words:
        return
    n = len(words) - 1
    blk = n // 5
    chunk = [w[0] for w in it["parole"][blk * 5: blk * 5 + 5]]
    d = ImageDraw.Draw(f)
    fo = font(F_SUB, 66)
    lines, cur = [], ""
    for w in chunk:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=fo) > W - 160 and cur:
            lines.append(cur); cur = w
        else:
            cur = test
    lines.append(cur)
    y = 1470
    chi = it["chi"]
    fl = font(F_SUB, 34)
    nm = NOME[chi]
    tw = d.textlength(nm, font=fl)
    d.rounded_rectangle([W / 2 - tw / 2 - 22, y - 78, W / 2 + tw / 2 + 22, y - 30], 24, fill=COLORE[chi], outline=INK, width=4)
    d.text((W / 2, y - 54), nm, font=fl, fill=INK, anchor="mm")
    for i, l in enumerate(lines):
        d.text((W // 2, y + 10 + i * 80), l, font=fo, fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)


def biglietto_sul_tavolo(frame, x0, y0, z, quando):
    """Dopo il buio: il biglietto bucato sul tavolo e la pozzanghera."""
    d = ImageDraw.Draw(frame)
    x, y = EP["bigl_xy"] or (TAV["A"], 1262)
    pts = [(x - 40, y - 10), (x + 30, y - 18), (x + 36, y + 6), (x - 34, y + 14)]
    d.polygon([((px - x0) * z, (py - y0) * z) for px, py in pts], fill=(244, 230, 186), outline=INK)
    sx, sy = (x - x0) * z, (y - y0) * z
    d.regular_polygon((sx, sy - 2 * z, 7 * z), 5, fill=INK)


# ------------------------------------------------------------------ render di un fotogramma
# scene in più definite dai singoli episodi: nome -> funzione(fr, t, dur)
SCENE_EXTRA = {}
ORE = {}


def fotogramma(fr, items):
    it = items[fr["idx"]]
    t = fr["t"]
    sc = it["scena"]
    # tempo dall'inizio della scena
    s0 = it["start"]
    j = fr["idx"]
    while j > 0 and items[j - 1]["scena"] == sc:
        j -= 1
        s0 = items[j]["start"]
    e1 = it["end"]
    k = fr["idx"]
    while k + 1 < len(items) and items[k + 1]["scena"] == sc:
        k += 1
        e1 = items[k]["end"]
    ts, dur = t - s0, e1 - s0
    ora = ORE.get(fr["idx"])
    if sc == "freddo":
        f = scena_freddo(fr, ts, dur)
    elif sc == "sigla":
        f = scena_sigla(ts, dur)
    elif sc == "missione":
        f = scena_missione(ts, dur)
    elif sc == "esterno":
        f = scena_esterno(ts, dur)
    elif sc == "ristorante":
        f = vagone(fr, t)
        if ts < 0.35:
            f = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), f.convert("RGB"), ts / 0.35).convert("RGBA")
    elif sc == "galleria":
        f = scena_galleria(ts, dur)
    elif sc == "buio":
        on = 1.0 if ts > 0.6 else (1.0 if int(ts * 20) % 3 else 0.4)
        ex = None
        if items[j].get("ombra") and 0.5 < ts < 2.3:
            kk = (ts - 0.5) / 1.8
            ex = lambda fr_, x0, y0, z, q: ombra_sul_muro(fr_, x0, y0, z, q, kk)
        f = vagone(fr, t, buio=0.8 if ex else 0.88, luce_f=on * (1.5 if ex else 1.0), extra=ex)
    elif sc == "luce":
        fl = 0.0
        if ts < 1.0 and items[j].get("accendi"):
            fl = 0.9 if int(ts * 14) % 3 == 0 or ts < 0.25 else 0.15
        f = vagone(fr, t, buio=fl, luce_f=1.0 if fl else None, extra=biglietto_sul_tavolo)
    elif sc == "biglietto":
        bstart = it["start"] if it.get("scena") == "biglietto" else s0
        f = scena_biglietto(ts, dur, 0.5 + 0.9)
    elif sc == "finestrino":
        f = finestrino(fr, ts, dur)
    elif sc in SCENE_EXTRA:
        f = SCENE_EXTRA[sc](fr, ts, dur)
    else:
        f = scena_finale(ts, dur)
    if sc in ("ristorante", "buio", "luce") and ora:
        intestazione(f, ora, t, allarme=(ora == "23:59"))
    if sc not in ("esterno", "freddo", "sigla", "missione") or (it.get("id") and sc != "missione"):
        sottotitoli(f, it, t)
    return f.convert("RGB")


# ------------------------------------------------------------------ audio
def audio(items, total):
    n = int(total * SR) + SR
    voce = np.zeros(n, np.float32)
    for it in items:
        if "audio" in it:
            A.add(voce, it["audio"] / (np.abs(it["audio"]).max() or 1) * 0.85, it["start"])
    sfx = np.zeros(n)
    mus = np.zeros(n)
    train = np.zeros(n)
    sc_t = {}
    for it in items:
        sc_t.setdefault(it["scena"], [it["start"], it["end"]])
        sc_t[it["scena"]][1] = it["end"]
        for off, nome, g in it.get("sfx", []):
            at = it["start"] + off
            if nome == "clac":
                A.add(sfx, A.clac(), at, 0.6 * g)
            elif nome == "porta":
                A.add(sfx, A.porta(), at, 0.5 * g)
            elif nome == "pop":
                A.add(sfx, A.pop(), at, 0.5 * g)
            elif nome == "rintocco":
                for k in range(3):
                    A.add(sfx, A.rintocco(392), at + k * 1.1, 0.35 * g * (1 - 0.2 * k))
            elif nome == "whoosh":
                A.add(sfx, A.whoosh(2.6), at, 0.8 * g)
            elif nome == "battito":
                A.add(sfx, A.battito(), at, 1.1 * g)
            elif nome == "ronzio":
                A.add(sfx, A.ronzio(1.0), at, 0.4 * g)
            elif nome == "colpo":
                A.add(sfx, A.colpo(), at, 0.8 * g)
            elif nome == "timbro":
                A.add(sfx, A.clac(), at, 0.8 * g)
                A.add(sfx, A.battito()[: int(0.2 * SR)], at, 1.2 * g)
            elif nome == "pagine":
                for q in range(6):
                    A.add(sfx, A._lp(A.RNG.standard_normal(int(0.12 * SR)), 3000) * np.hanning(int(0.12 * SR)), at + q * 0.16, 0.5 * g)
            elif nome == "tictac":
                tt = 0.0
                while tt < it["end"] - it["start"]:
                    A.add(sfx, A.tick(int(tt * 4) % 2 == 0), at + tt, 0.45)
                    tt += 0.5 - 0.25 * tt / (it["end"] - it["start"])
                A.add(sfx, A.rintocco(262), it["end"] - 0.1, 0.5)
    # treno: piu' forte fuori, ovattato al buio
    base = A.treno(total + 1, 1.0)
    vol = np.full(n, 0.18)
    for sc, (a, b) in sc_t.items():
        g = {"esterno": 0.45, "galleria": 0.7, "buio": 0.14, "biglietto": 0.08, "finestrino": 0.12, "finale": 0.2, "sigla": 0.05, "missione": 0.06, "freddo": 0.1}.get(sc, 0.18)
        vol[int(a * SR):int(b * SR)] = g
    k = int(0.3 * SR)
    vol = np.convolve(vol, np.ones(k) / k, mode="same")
    train[: len(base)] = base[:n] * vol[: len(base)]
    # musica
    a, b = sc_t["freddo"]
    A.add(mus, A.fade(A.drone(b - a, A.note(37)), 0.3, 0.2), a, 0.45)
    a, b = sc_t["sigla"]
    A.add(mus, A.fade(A.tema(b - a + 0.6, bpm=112, tensione=0.6), 0.05, 0.6), a, 0.75)
    for q in range(len(SIGLA)):
        A.add(sfx, A.whoosh(0.4), a + q * SIGLA_T, 0.35)
    A.add(sfx, A.clac(), a + len(SIGLA) * SIGLA_T + 0.75, 1.0)
    a, b = sc_t["missione"]
    A.add(mus, A.fade(A.tema(b - a, bpm=96, tensione=0.5), 0.3, 1.5), a, 0.5)
    a, b = sc_t["esterno"]
    A.add(mus, A.fade(A.tema(b - a + 1.0, bpm=84), 0.8, 1.2), a, 0.5)
    a, b = sc_t["ristorante"]
    # dal punto in cui inizia l'attesa della mezzanotte cresce la tensione
    t_attesa = [it["start"] for it in items if it.get("ora") == "23:59"][0]
    A.add(mus, A.fade(A.tema(t_attesa - a, bpm=96, root=50), 0.8, 1.5), a, 0.28)
    A.add(mus, A.fade(A.drone(b - t_attesa + 3.0), 1.5, 0.6), t_attesa - 1.0, 0.35)
    a, b = sc_t["buio"]
    A.add(mus, A.fade(A.drone(b - a + 0.5, A.note(37)), 0.6, 0.6), a, 0.4)
    a, b = sc_t["luce"]
    A.add(mus, A.fade(A.drone(sc_t.get("finestrino", (0, b))[1] - a, A.note(38)), 1.0, 1.0), a, 0.22)
    # abbassa musica e treno sotto le voci
    hop = 480
    env = np.abs(voce)
    env = np.repeat([env[i:i + hop].mean() for i in range(0, n, hop)], hop)[:n]
    speaking = np.convolve((env > 0.015).astype(float), np.ones(int(0.3 * SR)) / int(0.3 * SR), mode="same")
    duck = 1 - 0.55 * np.clip(speaking * 2, 0, 1)
    mix = voce + (mus * 0.6 + train * 0.6) * duck + sfx * 0.7
    mix = mix / (np.abs(mix).max() or 1) * 0.95
    return mix[: int(total * SR)].astype(np.float32)


def write_wav(path, a):
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


# ------------------------------------------------------------------ main
_G = {}


def _worker(args):
    a, b, path = args
    frames, items = _G["frames"], _G["items"]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                           "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for i in range(a, b):
        ff.stdin.write(fotogramma(frames[i], items).tobytes())
    ff.stdin.close()
    ff.wait()
    return path


def prepara():
    copione = json.load(open(os.path.join(HERE, COPIONE), encoding="utf-8"))
    voci = carica_voci(copione, os.path.join(HERE, "voci_" + COPIONE[8:-5]))
    items, total = timeline(copione, voci)
    ora = None
    for i, it in enumerate(items):
        ora = it.get("ora", ora)
        ORE[i] = ora
    frames = simula(items, total)
    return items, total, frames


def main():
    out = sys.argv[1]
    items, total, frames = prepara()
    print(f"Durata: {total:.1f} s, {len(frames)} fotogrammi")
    if "--anteprima" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--anteprima") + 1].split(",")]
        for tt in ts:
            fotogramma(frames[min(len(frames) - 1, int(tt * FPS))], items).save(f"{out}_{tt:05.1f}.jpg", quality=85)
        return
    _G["frames"], _G["items"] = frames, items
    tmp = "/tmp/parti_" + COPIONE[8:-5]
    os.makedirs(tmp, exist_ok=True)
    nproc = os.cpu_count() or 2
    step = math.ceil(len(frames) / nproc)
    jobs = [(i, min(len(frames), i + step), f"{tmp}/parte{k:02d}.mp4") for k, i in enumerate(range(0, len(frames), step))]
    with Pool(len(jobs)) as pool:
        parts = pool.map(_worker, jobs)
    with open(f"{tmp}/lista.txt", "w") as fl:
        for p in parts:
            fl.write(f"file '{p}'\n")
    write_wav(f"{tmp}/audio.wav", audio(items, total))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/lista.txt",
                    "-i", f"{tmp}/audio.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", out], check=True)
    print("Fatto:", out)


if __name__ == "__main__":
    main()
