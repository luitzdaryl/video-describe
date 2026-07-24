"""
video_describe/backend/server.py

FastAPI server exposing the video description pipeline to the Vue3
frontend.

Run with:
    uvicorn server:app --reload --port 8000
"""
import shutil
import tempfile
import uuid
from pathlib import Path

from fastapi import FastAPI, Form, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

import core
from models import MODEL_PRESETS
from prompts import PROMPT_TEMPLATES

MEDIA_ROOT = Path(tempfile.gettempdir()) / "video_describe_media"
MEDIA_ROOT.mkdir(exist_ok=True)

app = FastAPI(title="Video Description API")

# Vite's default dev server port. Add your production origin here too
# once you build/deploy the frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/media", StaticFiles(directory=MEDIA_ROOT), name="media")


@app.get("/api/models")
def list_models():
    return [{"key": key, **preset} for key, preset in MODEL_PRESETS.items()]


@app.get("/api/templates")
def list_templates():
    return [{"key": key, "text": text} for key, text in PROMPT_TEMPLATES.items()]


@app.post("/api/describe")
async def describe(
    video: UploadFile = File(...),
    model: str = Form("qwen2.5-vl-7b"),
    prompt: str = Form(""),
    template: str = Form(""),
    fps: float = Form(1.0),
    max_tokens: int = Form(300),
):
    job_id = uuid.uuid4().hex[:10]
    job_dir = MEDIA_ROOT / job_id
    job_dir.mkdir(parents=True, exist_ok=True)

    video_path = job_dir / video.filename
    with video_path.open("wb") as f:
        shutil.copyfileobj(video.file, f)

    final_prompt = prompt.strip() or PROMPT_TEMPLATES.get(template, PROMPT_TEMPLATES["summary"])

    result = core.run(model, str(video_path), final_prompt, fps=fps, max_tokens=max_tokens)

    thumb_names = core.extract_thumbnails(str(video_path), fps, job_dir / "thumbs")
    thumbnails = [f"/media/{job_id}/thumbs/{name}" for name in thumb_names]

    return {**result, "prompt": final_prompt, "thumbnails": thumbnails}
