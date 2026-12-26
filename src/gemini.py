"""Chiamate REST all'API Gemini (piano gratuito): testo, ricerca Google e voce."""
import base64, io, json, os, re, time, wave
import requests

API = "https://generativelanguage.googleapis.com/v1beta"
TEXT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
# Modelli da provare in ordine se uno non ha quota gratuita (errore 429).
FALLBACK = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3.8-flash", "gemini-3.5-flash"]
SEARCH_MODELS = [m for m in os.environ.get("GEMINI_SEARCH_MODELS", ",".join(FALLBACK)).split(",") if m]
TEXT_MODELS = list(dict.fromkeys([TEXT_MODEL] + FALLBACK))


class QuotaError(RuntimeError):
    pass
TTS_MODEL = os.environ.get("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")
# Il piano gratuito concede circa 10 richieste al giorno per modello: se finiscono si passa al successivo.
TTS_MODELS = list(dict.fromkeys([TTS_MODEL, "gemini-3.8-flash-lite-tts", "gemini-3.1-flash-tts-preview"]))


def _key():
    k = os.environ.get("GEMINI_API_KEY")
    if not k:
        raise RuntimeError("Manca il secret GEMINI_API_KEY")
    return k


def _post(url, body, tries=3):
    for i in range(tries):
        r = requests.post(url, json=body, headers={"x-goog-api-key": _key(), "Content-Type": "application/json"}, timeout=180)
        if r.status_code in (429, 500, 502, 503, 504) and i < tries - 1:
            time.sleep(15 * (i + 1))
            continue
        if r.status_code in (429, 404, 500, 502, 503, 504):  # senza quota o sovraccarico: si passa al modello successivo
            raise QuotaError(f"Gemini {r.status_code} (modello non disponibile o senza quota) su {url.split('/models/')[-1]}: {r.text[:200]}")
        if r.status_code >= 400:
            raise RuntimeError(f"Gemini {r.status_code}: {r.text[:800]}")
        return r.json()


def generate(prompt, system=None, search=False, json_out=False, temperature=0.9):
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": temperature}}
    if system:
        body["systemInstruction"] = {"parts": [{"text": system}]}
    if search:
        body["tools"] = [{"google_search": {}}]
    elif json_out:
        body["generationConfig"]["responseMimeType"] = "application/json"
    models = SEARCH_MODELS if search else TEXT_MODELS
    data, last = None, None
    for model in models:
        try:
            data = _post(f"{API}/models/{model}:generateContent", body)
            print(f"Gemini: uso {model}{' con ricerca Google' if search else ''}")
            break
        except QuotaError as e:
            print(e)
            last = e
    if data is None:
        if search:  # ultima spiaggia: senza ricerca Google
            print("Ricerca Google non disponibile, proseguo senza")
            return generate(prompt, system=system, search=False, json_out=json_out, temperature=temperature)
        raise last
    parts = data["candidates"][0]["content"]["parts"]
    text = "".join(p.get("text", "") for p in parts)
    return parse_json(text) if json_out else text


def parse_json(text):
    text = text.strip()
    m = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if m:
        text = m.group(1)
    start = min([i for i in (text.find("{"), text.find("[")) if i >= 0], default=0)
    return json.loads(text[start:])


# ------------------------------------------------------------------ voce
def _find_audio(obj):
    """Cerca nella risposta il primo blob audio in base64 (formati API diversi)."""
    if isinstance(obj, dict):
        if obj.get("type") == "audio" and "data" in obj:
            return obj["data"], obj.get("mime_type") or obj.get("mimeType") or ""
        if "inlineData" in obj and "data" in obj["inlineData"]:
            return obj["inlineData"]["data"], obj["inlineData"].get("mimeType", "")
        for v in obj.values():
            r = _find_audio(v)
            if r:
                return r
    elif isinstance(obj, list):
        for v in reversed(obj):
            r = _find_audio(v)
            if r:
                return r
    return None


def _to_wav(raw, mime):
    if raw[:4] == b"RIFF":
        return raw
    rate = 24000
    m = re.search(r"rate=(\d+)", mime or "")
    if m:
        rate = int(m.group(1))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(raw)
    return buf.getvalue()


def speak(text, voice, style):
    """Restituisce i byte di un file WAV con la battuta letta dalla voce scelta."""
    # 1) Interactions API (modelli TTS attuali), un modello dopo l'altro
    for model in TTS_MODELS:
        body = _tts_body(model, text, voice, style)
        try:
            found = _find_audio(_post(f"{API}/interactions", body, tries=1))
            if found:
                print(f"Voce: uso {model}")
                return _to_wav(base64.b64decode(found[0]), found[1])
        except RuntimeError as e:
            print(f"TTS {model} non riuscito: {str(e)[:200]}")
    # 2) generateContent classico
    body = {
        "contents": [{"parts": [{"text": f"Leggi in italiano con {style}: {text}"}]}],
        "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
            "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}},
    }
    model = os.environ.get("GEMINI_TTS_FALLBACK_MODEL", "gemini-2.5-flash-preview-tts")
    found = _find_audio(_post(f"{API}/models/{model}:generateContent", body, tries=1))
    if not found:
        raise RuntimeError("Nessun audio nella risposta TTS")
    return _to_wav(base64.b64decode(found[0]), found[1])


def _tts_body(model, text, voice, style):
    return {
        "model": model,
        "input": [{"type": "user_input", "content": [{
            "type": "text", "text": text,
            "annotations": [{"type": "speech_metadata", "style": style}]}]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": voice}]},
    }
