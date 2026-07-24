"""
Model presets for the video description pipeline.

All of these are quantized MLX conversions hosted under the
`mlx-community` org on Hugging Face and are pulled/cached automatically
the first time you run them.

family:
    "qwen"      -> uses `python -m mlx_vlm.generate ... --video --fps`
    "smolvlm2"  -> uses `python -m mlx_vlm.smolvlm_video_generate ... --video`
"""

MODEL_PRESETS = {
    "smolvlm2-500m": {
        "repo": "mlx-community/SmolVLM2-500M-Video-Instruct-mlx",
        "family": "smolvlm2",
        "approx_ram_gb": 2,
        "notes": "Smallest & fastest. Good for quickly testing the pipeline end-to-end.",
    },
    "qwen2.5-vl-3b": {
        "repo": "mlx-community/Qwen2.5-VL-3B-Instruct-4bit",
        "family": "qwen",
        "approx_ram_gb": 3,
        "notes": "Light, quick iteration, decent temporal understanding.",
    },
    "qwen2.5-vl-7b": {
        "repo": "mlx-community/Qwen2.5-VL-7B-Instruct-4bit",
        "family": "qwen",
        "approx_ram_gb": 6,
        "notes": "Recommended default on 32GB -- best quality/speed tradeoff.",
    },
    "qwen2.5-vl-32b": {
        "repo": "mlx-community/Qwen2.5-VL-32B-Instruct-4bit",
        "family": "qwen",
        "approx_ram_gb": 20,
        "notes": (
            "Max quality. Uses most of your 32GB -- close other heavy apps "
            "first, expect noticeably slower generation."
        ),
    },
}

# Qwen3-VL (newer generation) also has native video support in mlx-vlm and is
# worth adding once you've confirmed an exact tag -- quantized repo names on
# mlx-community change as new checkpoints get converted. Search
# https://huggingface.co/mlx-community for "Qwen3-VL" + your preferred size
# and drop the repo id in here the same way as the Qwen2.5-VL entries, e.g.:
#
# "qwen3-vl-8b": {
#     "repo": "mlx-community/<verify-exact-tag>",
#     "family": "qwen",
#     "approx_ram_gb": 6,
#     "notes": "Newer generation, stronger video-dynamics understanding.",
# },
