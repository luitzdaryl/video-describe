"""
video_describe/backend/fuse.py

Fuse the three streams (subtitles / spoken dialogue / visual scene) into ONE summary with a
local LLM (Ollama). The narrative comes from the dialogue+subtitles; the visual scene analysis
is used only for setting/atmosphere and temporal flow — so a verbose scene description can't
hijack the plot the dialogue actually tells. (Same lesson learned in the PTS pipeline.)

Robust to local model churn: if the requested fuse model isn't installed, it auto-falls back to
an available text/instruct model instead of hard-failing with a 404 (Ollama's "model not found").
"""
import requests

FUSE_INSTRUCTION = (
    "You are writing a concise program summary of about {target_words} words in {language}.\n"
    "The source below combines up to three streams from one video clip:\n"
    "  - ON-SCREEN SUBTITLES (OCR): burned-in captions, timestamped\n"
    "  - SPOKEN DIALOGUE (STT): transcribed audio, timestamped\n"
    "  - VISUAL SCENE (video model): what is shown and how it changes over time\n\n"
    "FIRST determine the story, the people, their emotions and the key events using ONLY the "
    "subtitles and dialogue, and build the summary around that narrative. THEN use the visual "
    "scene description only for setting, atmosphere, and how the scene changes over time. The "
    "visual description must NOT override or replace the narrative the dialogue conveys, and scene "
    "description must not dominate. Use the [MM:SS] timestamps to align what is said with what is "
    "shown. If a stream is empty, just rely on the others. Write in {language}."
)

# models that can't summarize (embeddings/rerankers); never pick these as a fusion fallback
_NON_CHAT_HINTS = ("embed", "bge", "rerank")
# preferred text/instruct fallbacks, best-first
_PREFERRED = ["gemma4:12b", "mistral-small3.2:latest", "mistral-small3.2",
              "llama3.2:latest", "qwen3.5:2b", "gpt-oss:20b"]


def _available_models(ollama_url: str) -> list:
    try:
        r = requests.get(f"{ollama_url.rstrip('/')}/api/tags", timeout=10)
        return [m["name"] for m in r.json().get("models", [])]
    except Exception:
        return []


def _resolve_model(requested: str, available: list) -> str:
    if requested in available:
        return requested
    for pref in _PREFERRED:
        if pref in available:
            return pref
    for name in available:  # any installed non-embedding, non-vision model
        low = name.lower()
        if not any(h in low for h in _NON_CHAT_HINTS) and "vl" not in low:
            return name
    return requested  # nothing usable; let the call fail with a clear error


def fuse(video_desc: str, transcript: str, subtitles: str, target_words: int = 120,
         language: str = "English", ollama_url: str = "http://127.0.0.1:11434",
         model: str = "gemma4:12b", timeout: int = 240) -> dict:
    blocks = []
    if (subtitles or "").strip():
        blocks.append("=== ON-SCREEN SUBTITLES (OCR) ===\n" + subtitles.strip())
    if (transcript or "").strip():
        blocks.append("=== SPOKEN DIALOGUE (STT) ===\n" + transcript.strip())
    if (video_desc or "").strip():
        blocks.append("=== VISUAL SCENE (video model) ===\n" + video_desc.strip())
    source = "\n\n".join(blocks) if blocks else "(no content extracted)"

    instruction = FUSE_INSTRUCTION.format(target_words=target_words, language=language)
    prompt = f"{instruction}\n\n{source}"

    resolved = _resolve_model(model, _available_models(ollama_url))
    resp = requests.post(
        f"{ollama_url.rstrip('/')}/api/chat",
        json={"model": resolved, "stream": False, "messages": [{"role": "user", "content": prompt}]},
        timeout=timeout,
    )
    resp.raise_for_status()
    summary = resp.json().get("message", {}).get("content", "").strip()
    return {"summary": summary, "fuse_model": resolved, "requested_model": model}
