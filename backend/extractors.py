"""
video_describe/backend/extractors.py

The two NON-visual streams that a vision-only video model can't provide:
  - transcribe_audio(): spoken dialogue via Whisper STT (the model has no audio input)
  - ocr_subtitles():    burned-in on-screen captions via OCR (reliable, unlike frame-VLM text reading)

Kept framework-free so cli.py / server.py / pipeline.py can all import it.
"""
import difflib
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

import cv2


def _clock(sec: float) -> str:
    sec = max(0, int(sec))
    return f"{sec // 60:02d}:{sec % 60:02d}"


def transcribe_audio(video_path: str, model_size: str = "small",
                     language: Optional[str] = None) -> dict:
    """Extract the audio track and transcribe it with faster-whisper.

    model_size: tiny/base/small/medium/large-v3. 'base' is inaccurate; 'small' is a good
    CPU default. Returns {text (timestamped), segments, language}.
    """
    from faster_whisper import WhisperModel

    wav = Path(tempfile.gettempdir()) / f"vd_audio_{os.getpid()}.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-i", video_path, "-ac", "1", "-ar", "16000", "-vn", str(wav)],
        capture_output=True, check=False,
    )
    if not wav.exists():
        return {"text": "", "segments": [], "note": "audio extraction failed (no ffmpeg or no audio track)"}

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, info = model.transcribe(str(wav), language=language, vad_filter=True)
    segs = []
    for s in segments:
        t = (s.text or "").strip()
        if t:
            segs.append({"start": round(s.start, 1), "end": round(s.end, 1), "text": t})
    wav.unlink(missing_ok=True)
    text = "\n".join(f"[{_clock(x['start'])}] {x['text']}" for x in segs)
    return {"text": text, "segments": segs, "language": getattr(info, "language", None)}


def ocr_subtitles(video_path: str, fps: float = 1.0, roi_frac: float = 0.30,
                  max_lines: int = 80) -> dict:
    """Sample frames and OCR the burned-in caption region (bottom `roi_frac` of the frame).

    Uses RapidOCR (PP-OCR models in ONNX; good for CJK). Consecutive near-duplicate lines are
    collapsed so a caption held on screen for several frames appears once. Returns {text, lines}.
    """
    from rapidocr_onnxruntime import RapidOCR

    ocr = RapidOCR()
    cap = cv2.VideoCapture(video_path)
    vfps = cap.get(cv2.CAP_PROP_FPS) or 30
    step = max(int(vfps / fps), 1) if fps > 0 else int(vfps)
    lines = []
    idx = 0
    last = ""
    while cap.isOpened() and len(lines) < max_lines:
        ret, frame = cap.read()
        if not ret:
            break
        if idx % step == 0:
            h, w = frame.shape[:2]
            crop = frame[int(h * (1 - roi_frac)):h, 0:w]
            result, _ = ocr(crop)
            if result:
                txt = " ".join(r[1] for r in result).strip()
                # drop consecutive near-duplicates (same caption across frames)
                if txt and difflib.SequenceMatcher(None, txt, last).ratio() < 0.8:
                    lines.append({"time": round(idx / vfps, 1), "text": txt})
                    last = txt
        idx += 1
    cap.release()
    text = "\n".join(f"[{_clock(x['time'])}] {x['text']}" for x in lines)
    return {"text": text, "lines": lines}
