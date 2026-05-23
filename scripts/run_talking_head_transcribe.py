from __future__ import annotations

import json
import os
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

from travel_video_factory.models import ProjectBrief
from travel_video_factory.registry import build_registry
from travel_video_factory.workflows import run_workflow


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: py -3 scripts/run_talking_head_transcribe.py <input_video>")
        return 1

    input_video = Path(sys.argv[1]).resolve()
    registry = build_registry()
    result = run_workflow(
        registry=registry,
        module_names=["transcription"],
        initial_artifacts={
            "project_brief": ProjectBrief(
                topic="demo talking head",
                platform="douyin",
                video_type="talking_head",
                audience="demo audience",
                goals=["transcribe spoken content"],
            )
        },
        config_overrides={
            "transcription": {
                "audio_path": str(input_video),
                "model_name": "small",
                "language": "zh",
                "initial_prompt": "这是一段中文旅游口播视频，请准确识别数字、地名、路线、价格和口语表达。",
            }
        },
    )
    print(
        json.dumps(
            {
                "segments": [
                    {"text": token.text, "start": token.start, "end": token.end}
                    for token in result.artifacts["transcript"].tokens
                ]
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
