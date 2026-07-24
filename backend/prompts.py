"""
Prompt templates for video description.
Pass --template <name> to cli.py, or --prompt "..." for something custom.
"""

PROMPT_TEMPLATES = {
    "summary": (
        "Watch this video and write a concise, one-paragraph summary of what "
        "happens, in the order it happens."
    ),
    "detailed_actions": (
        "List every distinct action or event in this video as a numbered, "
        "chronological list. Be specific about what changes between steps."
    ),
    "accessibility": (
        "Describe this video as an audio-description track for a blind "
        "viewer: describe the setting, who or what is present, and what "
        "happens, in plain, literal language."
    ),
    "anomaly": (
        "Watch this video closely and report anything unusual, unexpected, "
        "or out of place. If nothing unusual happens, say so explicitly."
    ),
}
