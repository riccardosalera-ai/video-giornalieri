# Video giornalieri con le marionette

Ogni mattina un workflow di GitHub Actions crea e pubblica un cartone animato di circa 40-50 secondi:
**Lia**, un cactus entusiasta, e **Gino**, una moka sarcastica, commentano la notizia del giorno.

| Passo | Chi lo fa |
|---|---|
| Argomento del giorno (ricerca Google) | Agente Redattore, Gemini |
| Copione comico con fatti verificati | Agente Sceneggiatore, Gemini |
| Controllo qualità (max 2 riscritture) | Agente Revisore, Gemini |
| Voci di Lia e Gino | Gemini TTS |
| Animazione delle marionette e montaggio | Python + ffmpeg (`src/render.py`) |
| Titolo, didascalia e hashtag | Agente Social manager, Gemini |
| Pubblicazione su YouTube Shorts, Instagram Reels, TikTok | Buffer |

Costo: 0 € con i piani gratuiti di GitHub, Gemini e Buffer.

## Configurazione (una volta sola)

In **Settings → Secrets and variables → Actions** del repository:

**Secrets**
- `GEMINI_API_KEY`: la chiave da [Google AI Studio](https://aistudio.google.com/apikey)
- `BUFFER_API_KEY`: la chiave API da Buffer, **Settings → API** ([publish.buffer.com/settings/api](https://publish.buffer.com/settings/api))

**Variables** (facoltative)
- `MODALITA`: `bozza` (predefinito: i video finiscono in bozza su Buffer e li approvi dall'app), oppure `pubblica` per pubblicare subito, oppure `nessuna` per creare solo il video
- `BUFFER_SERVIZI`: quali canali usare, per esempio `youtube,instagram,tiktok`
- `BUFFER_ORG_ID`: solo se in Buffer hai più organizzazioni
- `GEMINI_MODEL`, `GEMINI_TTS_MODEL`: per cambiare modello Gemini

Su Buffer collega i canali YouTube, Instagram (account professionale) e TikTok. Il piano gratuito ne copre 3.

## Uso

- Il workflow parte da solo ogni giorno alle 7:00 (ora italiana).
- Per una prova: **Actions → Video giornaliero → Run workflow**, poi scegli `nessuna` (solo video), `bozza` o `pubblica`.
- Il video, le voci e i testi si scaricano dagli **Artifacts** del run. Il riepilogo con il copione compare nella pagina del run.
- `data/storico.json` tiene gli argomenti già trattati, così non si ripetono.

## In locale

```bash
pip install -r requirements.txt   # serve anche ffmpeg
python src/main.py --demo         # video di prova senza nessuna API
GEMINI_API_KEY=... python src/main.py --modalita nessuna
BUFFER_API_KEY=... python scripts/buffer_check.py   # controlla i canali collegati a Buffer
```

## Personaggi

Le marionette sono disegnate dal codice in `src/puppets.py`, quindi sono sempre identiche. Personalità e voci si trovano in `src/cast.py`.
