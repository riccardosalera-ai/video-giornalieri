"""Pipeline giornaliera: argomento -> copione -> voci -> video -> pubblicazione.

Uso:
  python src/main.py --modalita bozza      # crea il video e lo mette in bozza su Buffer (approvazione)
  python src/main.py --modalita pubblica   # pubblica subito
  python src/main.py --modalita nessuna    # crea solo il video (prova)
  python src/main.py --demo                # nessuna API: copione di esempio e voce finta
"""
import argparse, datetime, json, os, sys
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render
from cast import CAST

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORICO = os.path.join(ROOT, "data/storico.json")

DEMO = {
    "titolo_schermo": "Oggi si consegnano i Nobel",
    "battute": [
        {"chi": "LIA", "testo": "Gino! Oggi a Stoccolma consegnano i premi Nobel!"},
        {"chi": "GINO", "testo": "Bello. E a me chi lo dà un premio per essermi svegliato alle sei?"},
        {"chi": "LIA", "testo": "Lo sai che Alfred Nobel aveva inventato la dinamite?"},
        {"chi": "GINO", "testo": "Finalmente uno che capisce il mio umore la mattina."},
    ],
}


def carica_storico():
    if os.path.exists(STORICO):
        return json.load(open(STORICO, encoding="utf-8"))
    return []


def salva_storico(storico):
    with open(STORICO, "w", encoding="utf-8") as f:
        json.dump(storico, f, ensure_ascii=False, indent=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modalita", default=os.environ.get("MODALITA", "bozza"), choices=["bozza", "pubblica", "nessuna"])
    ap.add_argument("--demo", action="store_true")
    args = ap.parse_args()

    oggi = datetime.datetime.now(ZoneInfo("Europe/Rome")).date()
    out_dir = os.path.join(ROOT, "output", oggi.isoformat())
    os.makedirs(out_dir, exist_ok=True)
    video = os.path.join(out_dir, f"video-{oggi.isoformat()}.mp4")

    import agents
    date_label = f"{oggi.day} {agents.MESI[oggi.month - 1]}"

    if args.demo:
        notizia, copione = {"argomento": "Premi Nobel"}, DEMO
        voci = [render.babble(b["testo"], 120 if b["chi"] == "GINO" else 260) for b in copione["battute"]]
        testi = {"titolo_youtube": "Demo #shorts", "didascalia": "Demo"}
    else:
        import gemini
        storico = carica_storico()
        notizia = agents.redattore(oggi, storico)
        print("Argomento:", json.dumps(notizia, ensure_ascii=False, indent=1))
        copione = agents.crea_copione(oggi, notizia)
        print("Copione:", json.dumps(copione, ensure_ascii=False, indent=1))
        voci = []
        for i, b in enumerate(copione["battute"]):
            c = CAST[b["chi"]]
            try:
                wav = gemini.speak(b["testo"], c["voce"], c["stile_voce"])
                open(os.path.join(out_dir, f"battuta-{i + 1:02d}.wav"), "wb").write(wav)
                voci.append(render.read_wav(wav))
            except Exception as e:  # la voce non deve bloccare tutto
                print(f"Voce non disponibile per la battuta {i + 1} ({e}); uso il borbottio")
                voci.append(render.babble(b["testo"], 120 if b["chi"] == "GINO" else 260))
        testi = agents.social_manager(oggi, notizia, copione)

    durata = render.render(copione, voci, date_label, video, tmpdir=out_dir)
    json.dump({"data": oggi.isoformat(), "notizia": notizia, "copione": copione, "testi": testi, "durata": durata},
              open(os.path.join(out_dir, "dettagli.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    esiti = None
    if args.modalita != "nessuna" and not args.demo:
        import buffer_api
        esiti = buffer_api.pubblica(video, testi, bozza=(args.modalita == "bozza"))

    if not args.demo:
        storico = carica_storico()
        storico.append({"data": oggi.isoformat(), "argomento": notizia.get("argomento"),
                        "titolo": testi.get("titolo_youtube"), "modalita": args.modalita, "buffer": esiti})
        salva_storico(storico)

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(f"## {copione['titolo_schermo']}\n\n**Argomento:** {notizia.get('argomento')}\n\n")
            f.write(f"**Titolo:** {testi['titolo_youtube']}\n\n**Didascalia:**\n\n{testi['didascalia']}\n\n### Copione\n\n")
            for b in copione["battute"]:
                f.write(f"- **{b['chi']}**: {b['testo']}\n")
            f.write(f"\n**Durata:** {durata:.1f} s · **Modalità:** {args.modalita} · **Buffer:** {esiti}\n")
    if esiti and any(str(v).startswith("ERRORE") for v in esiti.values()):
        sys.exit(1)


if __name__ == "__main__":
    main()
