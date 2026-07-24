#!/usr/bin/env python3
"""
video_describe/backend/cli.py

Command-line video description tool built on mlx-vlm. Useful for quick
terminal testing without spinning up the API + Vue frontend.

Usage:
    python cli.py --video clip.mp4 --model qwen2.5-vl-7b --template summary
    python cli.py --video clip.mp4 --model smolvlm2-500m --prompt "List the actions in order."
"""
import argparse
from pathlib import Path

import core
import pipeline
from models import MODEL_PRESETS
from prompts import PROMPT_TEMPLATES


def main():
    ap = argparse.ArgumentParser(
        description="Describe a video using a local video-native VLM (MLX / Apple Silicon)."
    )
    ap.add_argument("--video", required=True, help="Path to the video file (.mp4, .mov, etc.)")
    ap.add_argument("--model", default="qwen2.5-vl-7b", choices=MODEL_PRESETS.keys(),
                     help="Which local model preset to use.")
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--template", choices=PROMPT_TEMPLATES.keys(),
                        help="Use a predefined prompt template.")
    group.add_argument("--prompt", help="Provide your own custom prompt instead of a template.")
    ap.add_argument("--fps", type=float, default=1.0, help="Frames per second to sample from the video.")
    ap.add_argument("--max-tokens", type=int, default=300, help="Max tokens in the generated description.")
    ap.add_argument("--max-pixels", default=None,
                     help="Optional cap on frame resolution, e.g. 224x224 (lowers memory use).")
    ap.add_argument("--save", help="Optional path to save the description as a text file.")
    ap.add_argument("--full", action="store_true",
                     help="Full 3-stream pipeline: video + audio STT + subtitle OCR, fused into one summary.")
    ap.add_argument("--stt-model", default="small", help="Whisper size for --full (tiny/base/small/medium/large-v3).")
    ap.add_argument("--fuse-model", default="gemma4:12b", help="Local Ollama model used to fuse the streams in --full.")
    ap.add_argument("--words", type=int, default=120, help="Target word count for the fused summary (--full).")
    ap.add_argument("--language", default="English", help="Language of the fused summary (--full).")
    args = ap.parse_args()

    prompt = args.prompt or PROMPT_TEMPLATES[args.template or "summary"]

    if args.full:
        print(f"-> FULL pipeline (video + STT + OCR + fusion) on {args.video}\n", flush=True)
        r = pipeline.describe_full(
            args.model, args.video, prompt, fps=args.fps, max_tokens=args.max_tokens,
            stt_model=args.stt_model, fuse_model=args.fuse_model,
            target_words=args.words, language=args.language,
        )
        print("=== VISUAL (video model) ===\n" + (r["video_description"] or "(none)") + "\n")
        print("=== SPOKEN DIALOGUE (STT) ===\n" + (r["transcript"].get("text") or "(none)") + "\n")
        print("=== ON-SCREEN SUBTITLES (OCR) ===\n" + (r["subtitles"].get("text") or "(none)") + "\n")
        print("=== FUSED SUMMARY ===\n" + (r["fused_summary"] or "(none)") + "\n")
        print("meta:", r["meta"])
        if args.save:
            Path(args.save).write_text(r["fused_summary"] or "")
            print(f"\nSaved fused summary to {args.save}")
        return

    print(f"-> Model : {MODEL_PRESETS[args.model]['repo']}")
    print(f"-> Video : {args.video}")
    print(f"-> Prompt: {prompt}\n")
    print("Running locally -- first call for a given model also downloads+caches its weights.\n")

    result = core.run(args.model, args.video, prompt, args.fps, args.max_tokens, args.max_pixels)

    print(f"--- Description ({result['elapsed_sec']}s) ---")
    print(result["stdout"] or "(no output -- check stderr below)")
    if result["stderr"]:
        print("\n--- stderr / logs ---")
        print(result["stderr"])

    if args.save:
        Path(args.save).write_text(result["stdout"])
        print(f"\nSaved to {args.save}")


if __name__ == "__main__":
    main()
