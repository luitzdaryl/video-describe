# Video Description Bay (MLX + FastAPI + Vue3)

A portfolio project: feed a video in, get a natural-language description
out, running entirely locally on an M-series Mac -- no frames manually
exported to disjointed `.jpg` files, no cloud API calls.

## Architecture

MLX (Apple's ML framework) only runs from Python, so this is a small
two-part app:

```
frontend/   Vue3 + Vite UI  -- upload, model/prompt selection, results
backend/    FastAPI server  -- wraps mlx-vlm, exposes a small JSON API
```

The frontend never talks to the model directly; it calls the FastAPI
server, which shells out to `mlx-vlm` and returns the description as JSON.

## Why not Ollama?

As of mid-2026, Ollama still doesn't support attaching a video directly to
a model the way it does images -- vision models there only accept
independent static images. Feed it 30 frames and it reads them as 30
disjointed pictures with no sense of order or motion, and packing that many
images into context tends to blow past available VRAM. Any "video"
workflow built on Ollama today ends up being N disconnected frame
descriptions stitched together after the fact.

## Why this works instead

The models used here are *video-native*: they encode short frame-pairs into
temporal tokens via a 3D convolution patch embedding, and use M-RoPE, a
rotary position embedding that gives the model an explicit sense of *time*
as its own axis -- not just height and width. That's the architectural
difference between "30 unrelated photos" and "one continuous sequence."

[`mlx-vlm`](https://github.com/Blaizzy/mlx-vlm) is the library that exposes
this on Apple Silicon via MLX, with a `--video` flag that handles frame
sampling and temporal encoding for you.

## Setup

### Backend

```
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn server:app --reload --port 8000 

or this one:
python3 -m uvicorn server:app --reload --port 8000
```

The first run of any given model downloads and caches its weights from
Hugging Face (a few GB depending on model size).

### Frontend

```
cd frontend
npm install
npm run dev
```

Open the printed local URL (default `http://localhost:5173`). The Vite dev
server proxies `/api` and `/media` to the FastAPI backend on `:8000` (see
`vite.config.js`), so run both at once.

### CLI (optional, no frontend needed)

```
cd backend
python cli.py --video clip.mp4 --model qwen2.5-vl-7b --template summary
python cli.py --video clip.mp4 --model smolvlm2-500m --prompt "List the actions in order."
```

## Model presets (see `backend/models.py`)

| Key             | ~RAM  | Notes                                          |
|-----------------|-------|-------------------------------------------------|
| smolvlm2-500m   | 2 GB  | Fastest, good for testing the pipeline itself   |
| qwen2.5-vl-3b   | 3 GB  | Light, quick iteration                          |
| qwen2.5-vl-7b   | 6 GB  | **Recommended default on 32GB**                 |
| qwen2.5-vl-32b  | 20 GB | Max quality, uses most of 32GB, slower          |

On a 32GB Mac Mini you have comfortable headroom to run `qwen2.5-vl-7b` as
your daily driver and occasionally spin up `qwen2.5-vl-32b` for a
higher-quality comparison run.

## Prompt templates (see `backend/prompts.py`)

- `summary` -- one-paragraph chronological summary
- `detailed_actions` -- numbered list of events in order
- `accessibility` -- audio-description style narration
- `anomaly` -- flags anything unusual or unexpected

## Design notes

The frontend leans into the subject rather than a generic dashboard look:
a warm graphite "editing bay" palette (amber for the active/record state,
teal for in-progress/data state), IBM Plex Mono for labels and headers
(instrument-panel feel) paired with IBM Plex Sans for body copy, and a
signature filmstrip element -- sprocket holes, sampled-frame thumbnails,
and a scanning line while a description is being generated -- that visually
echoes the fps-sampling concept the README above explains. Reduced-motion
is respected throughout.

## Portfolio angle ideas

- Run the same clip through 2-3 model sizes and report output quality vs.
  latency vs. memory footprint in a small table.
- Actually build the naive "N independent JPGs into a static VLM" version
  alongside this one and show, side by side, how it loses the flow of
  movement and pacing that this video-native approach keeps -- a strong
  before/after narrative for a write-up.

## Notes

- `--fps` (CLI) / the FPS field (UI) controls how densely the video is
  sampled for the model; higher values pick up faster action but cost more
  memory/time. The frame-strip thumbnails in the UI are a *display aid*
  only, extracted separately with OpenCV -- the model does its own internal
  sampling when it reads the video file directly.
- `--max-pixels 224x224` (CLI) trims frame resolution if a run is too slow
  or memory-heavy on a given model.
- Exact `mlx-community` repo tags occasionally change as new quantizations
  are published -- if a model string 404s, check
  https://huggingface.co/mlx-community for the current tag and update
  `backend/models.py`.
