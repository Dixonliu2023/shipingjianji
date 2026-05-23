from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

STABLE_ROOT = Path(r"C:\Tools\travel-video-factory")
SKILL_ROOT = Path(__file__).resolve().parents[1]
LOCAL_APP_SRC = SKILL_ROOT / "src"
APP_SRC = LOCAL_APP_SRC if LOCAL_APP_SRC.exists() else STABLE_ROOT / "app" / "src"
if str(APP_SRC) not in sys.path:
    sys.path.insert(0, str(APP_SRC))

os.environ.setdefault("TVF_FFMPEG_EXE", r"C:\Tools\ffmpeg\bin\ffmpeg.exe")
os.environ.setdefault("WHISPER_MODELS_DIR", r"C:\Tools\whisper-models")

from travel_video_factory.media.ffmpeg_runtime import resolve_ffmpeg_executable
from travel_video_factory.models import ProjectBrief
from travel_video_factory.registry import build_registry
from travel_video_factory.workflows import run_workflow


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: py -3 scripts/run_talking_head_diagnose.py <input_video>")
        return 1

    input_video = Path(sys.argv[1]).resolve()
    registry = build_registry()
    workflow_result = run_workflow(
        registry=registry,
        module_names=["transcription", "speech_cleanup"],
        initial_artifacts={
            "project_brief": ProjectBrief(
                topic="diagnosis",
                platform="douyin",
                video_type="talking_head",
                audience="internal",
                goals=["diagnose transcript and silence quality"],
            )
        },
        config_overrides={
            "transcription": {
                "audio_path": str(input_video),
                "model_name": "small",
                "language": "zh",
                "initial_prompt": "这是一段中文旅游口播视频，请准确识别数字、地名、路线、价格和口语表达。",
            },
            "speech_cleanup": {
                "profile": "balanced",
            },
        },
    )

    ffmpeg = resolve_ffmpeg_executable()
    silence_cmd = [
        ffmpeg,
        "-i",
        str(input_video),
        "-af",
        "silencedetect=noise=-35dB:d=0.25",
        "-f",
        "null",
        "-",
    ]
    silence_result = subprocess.run(silence_cmd, capture_output=True, text=True, check=False)
    print(
        json.dumps(
            {
                "transcript_segments": [
                    {"text": token.text, "start": token.start, "end": token.end}
                    for token in workflow_result.artifacts["transcript"].tokens
                ],
                "removed_segments": [
                    {
                        "start": segment.start,
                        "end": segment.end,
                        "reason": segment.reason,
                        "text": segment.text,
                    }
                    for segment in workflow_result.artifacts["removed_segments"]
                ],
                "risky_cuts": [
                    {
                        "start": cut.start,
                        "end": cut.end,
                        "reason": cut.reason,
                        "details": cut.details,
                    }
                    for cut in workflow_result.artifacts["risky_cuts"]
                ],
                "silence_report": silence_result.stderr,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
