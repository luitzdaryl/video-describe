"""
video_describe/backend/pipeline.py

The full three-stream describer:
    VISUAL  (mlx video model, temporal)  +  AUDIO (Whisper STT)  +  SUBTITLES (OCR)
    -> fused into one summary by a local LLM (dialogue-first).

A vision-only video model can't hear speech or reliably read burned-in captions, so those two
streams are extracted separately and fused. This mirrors the pipeline intended for PTS.
"""
import core
import extractors
import fuse


def describe_full(model_key: str, video_path: str, prompt: str, fps: float = 1.0,
                  max_tokens: int = 300, stt_model: str = "small", ocr_fps: float = 1.0,
                  fuse_model: str = "gemma4:12b", target_words: int = 120,
                  language: str = "English") -> dict:
    # 1) VISUAL — native temporal video description (mlx)
    vid = core.run(model_key, video_path, prompt, fps=fps, max_tokens=max_tokens)
    video_desc = core.clean_generation(vid.get("stdout", ""))

    # 2) AUDIO — spoken dialogue (Whisper)
    try:
        audio = extractors.transcribe_audio(video_path, model_size=stt_model)
    except Exception as exc:  # keep the pipeline alive if a stream fails
        audio = {"text": "", "segments": [], "error": str(exc)}

    # 3) SUBTITLES — burned-in captions (OCR)
    try:
        subs = extractors.ocr_subtitles(video_path, fps=ocr_fps)
    except Exception as exc:
        subs = {"text": "", "lines": [], "error": str(exc)}

    # 4) FUSE — dialogue-first synthesis
    try:
        fused = fuse.fuse(video_desc, audio.get("text", ""), subs.get("text", ""),
                          target_words=target_words, language=language, model=fuse_model)
        fused_summary = fused.get("summary", "")
        fuse_err = ""
    except Exception as exc:
        fused_summary, fuse_err = "", str(exc)

    return {
        "video_description": video_desc,
        "transcript": audio,
        "subtitles": subs,
        "fused_summary": fused_summary,
        "meta": {
            "video_model": vid.get("repo"),
            "video_sec": vid.get("elapsed_sec"),
            "video_returncode": vid.get("returncode"),
            "stt_model": stt_model,
            "fuse_model": fuse_model,
            "fuse_error": fuse_err,
        },
    }
