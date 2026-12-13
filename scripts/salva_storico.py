"""Salva su main le novita' di data/ senza conflitti, anche se nel frattempo e' girato un altro video.

Confronta lo storico locale con quello del commit di partenza, riapplica solo le voci nuove sopra
la versione piu' recente di main e copia quiz.json. Uso: python scripts/salva_storico.py
"""
import json, os, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def sh(*a, check=True):
    return subprocess.run(a, check=check, capture_output=True, text=True).stdout


def leggi(rev, path):
    try:
        return json.loads(sh("git", "show", f"{rev}:{path}"))
    except Exception:
        return None


locale = json.load(open("data/storico.json", encoding="utf-8"))
base = leggi("HEAD", "data/storico.json") or []
chiavi = {json.dumps(x, sort_keys=True) for x in base}
nuove = [x for x in locale if json.dumps(x, sort_keys=True) not in chiavi]
quiz = open("data/quiz.json", encoding="utf-8").read() if os.path.exists("data/quiz.json") else None
quiz_base = leggi("HEAD", "data/quiz.json")
if not nuove and (quiz is None or (quiz_base is not None and json.loads(quiz) == quiz_base)):
    print("Niente da salvare"); sys.exit(0)

for tentativo in range(5):
    sh("git", "fetch", "-q", "origin", "main")
    sh("git", "reset", "-q", "--hard", "origin/main")
    st = json.load(open("data/storico.json", encoding="utf-8")) if os.path.exists("data/storico.json") else []
    st += nuove
    json.dump(st, open("data/storico.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    if quiz is not None:
        open("data/quiz.json", "w", encoding="utf-8").write(quiz)
    sh("git", "add", "data/")
    if not sh("git", "status", "--porcelain").strip():
        print("Gia' salvato"); break
    sh("git", "commit", "-q", "-m", f"Storico: video del {time.strftime('%F')}")
    if subprocess.run(["git", "push", "-q", "origin", "HEAD:main"]).returncode == 0:
        print(f"Storico salvato ({len(nuove)} voci nuove)"); break
    time.sleep(5)
else:
    sys.exit("Storico non salvato")
