"""Registra le voci di un copione della serie con Gemini TTS.

Per risparmiare la quota gratuita fa UNA richiesta per personaggio (tutte le sue
battute, separate da pause) e salva serie_treno/voci_.../<PERSONAGGIO>.wav.
La divisione in battute si fa poi al montaggio. Se il file c'e' gia', lo salta. Le battute con "riusa" prendono la voce da un
altro copione e non si registrano.

    python serie_treno/voci.py serie_treno/copione_pilota.json serie_treno/voci_pilota
"""
import json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import gemini  # noqa: E402


def main(copione, out_dir):
    c = json.load(open(copione, encoding="utf-8"))
    os.makedirs(out_dir, exist_ok=True)
    errori = []
    for chi, info in c["cast"].items():
        path = os.path.join(out_dir, f"{chi}.wav")
        if os.path.exists(path):
            print(f"{chi}: gia' registrato")
            continue
        battute = [b["testo"] for b in c["battute"] if b["chi"] == chi and not b.get("riusa")]
        if not battute:
            continue
        testo = "\n\n".join(battute)
        stile = info["stile"] + (". Fai una pausa netta di un secondo e mezzo tra una frase e l'altra" if len(battute) > 1 else "")
        try:
            wav = gemini.speak(testo, info["voce"], stile)
            open(path, "wb").write(wav)
            print(f"{chi}: {len(battute)} battute registrate")
        except Exception as e:
            print(f"{chi}: voce non riuscita ({e})")
            errori.append(chi)
    if errori:
        print("Mancano:", ", ".join(errori))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
