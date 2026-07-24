"""
video_describe/backend/core.py

Core logic for the video description pipeline: building/running the
mlx-vlm command, and extracting preview thumbnails for the UI.

This module has no CLI or web framework dependencies -- both cli.py and
server.py import from it, so the actual model-calling logic lives in
exactly one place.
"""
import subprocess
import sys
import time
from pathlib import Path
from typing import List, Optional

import cv2

from models import MODEL_PRESETS


def build_command(model_key: str, video_path: str, prompt: str, fps: float,
                   max_tokens: int, max_pixels: Optional[str]) -> list:
    preset = MODEL_PRESETS[model_key]
    repo = preset["repo"]
    family = preset["family"]

    if family == "smolvlm2":
        cmd = [
            sys.executable, "-m", "mlx_vlm.smolvlm_video_generate",
            "--model", repo,
            "--prompt", prompt,
            "--video", video_path,
        ]
    else:  # qwen family (and anything else using the generic video path)
        cmd = [
            sys.executable, "-m", "mlx_vlm.generate",
            "--model", repo,
            "--max-tokens", str(max_tokens),
            "--prompt", prompt,
            "--video", video_path,
            "--fps", str(fps),
        ]
        if max_pixels:
            w, h = max_pixels.lower().split("x")
            cmd += ["--max-pixels", w, h]

    return cmd


def run(model_key: str, video_path: str, prompt: str, fps: float = 1.0,
        max_tokens: int = 300, max_pixels: Optional[str] = None) -> dict:
    if not Path(video_path).exists():
        raise FileNotFoundError(f"Video not found: {video_path}")
    if model_key not in MODEL_PRESETS:
        raise ValueError(f"Unknown model '{model_key}'. Choices: {list(MODEL_PRESETS)}")

    cmd = build_command(model_key, video_path, prompt, fps, max_tokens, max_pixels)

    start = time.time()
    result = subprocess.run(cmd, capture_output=True, text=True)
    elapsed = time.time() - start

    return {
        "model": model_key,
        "repo": MODEL_PRESETS[model_key]["repo"],
        "elapsed_sec": round(elapsed, 1),
        "stdout": result.stdout.strip(),
        "stderr": result.stderr.strip(),
        "returncode": result.returncode,
    }


def clean_generation(stdout: str) -> str:
    """Extract just the model's generated description from mlx_vlm.generate stdout.

    mlx_vlm prints the echoed prompt and stats between '==========' delimiters, and sometimes
    leaks chat-template tokens / a stray 'addCriterion' at the start of the assistant turn.
    This returns only the human-readable description.
    """
    if not stdout:
        return ""
    parts = stdout.split("==========")
    body = parts[1] if len(parts) >= 3 else (parts[-1] if parts else stdout)
    low = body.lower()
    if "assistant" in low:  # drop the echoed prompt; keep what's after the assistant marker
        body = body[low.rindex("assistant") + len("assistant"):]
    for junk in ("<|im_start|>", "<|im_end|>", "<|vision_start|>", "<|vision_end|>",
                 "<|video_pad|>", "addCriterion"):
        body = body.replace(junk, "")
    return body.strip()


def extract_thumbnails(video_path: str, fps: float, out_dir: Path,
                        max_frames: int = 12) -> List[str]:
    """
    Pull a handful of frames at roughly the requested sampling rate, purely
    so the UI can show what's being sampled. This is a display aid only --
    the model does its own internal frame sampling and temporal encoding
    when it reads --video directly, this does not feed frames to it
    separately.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(video_path)
    video_fps = cap.get(cv2.CAP_PROP_FPS) or 30

    step = max(int(video_fps / fps), 1) if fps > 0 else int(video_fps)
    saved = []
    idx = 0
    count = 0
    while cap.isOpened() and count < max_frames:
        ret, frame = cap.read()
        if not ret:
            break
        if idx % step == 0:
            fname = f"frame_{count:03d}.jpg"
            fpath = out_dir / fname
            cv2.imwrite(str(fpath), frame)
            saved.append(fname)
            count += 1
        idx += 1
    cap.release()
    return saved
