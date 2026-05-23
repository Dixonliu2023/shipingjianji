from __future__ import annotations

import json
import sys
from pathlib import Path

from travel_video_factory.media.ffmpeg_cleanup import execute_cleanup_plan
from travel_video_factory.models import ProjectBrief
from travel_video_factory.registry import build_registry
from travel_video_factory.workflows import run_workflow


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: py -3 scripts/run_talking_head_demo.py <input_video> <output_video>")
        return 1

    input_video = Path(sys.argv[1]).resolve()
    output_video = Path(sys.argv[2]).resolve()
    registry = build_registry()

    initial_artifacts = {
        "project_brief": ProjectBrief(
            topic="demo talking head",
            platform="douyin",
            video_type="talking_head",
            audience="demo audience",
            goals=["remove pauses and filler words"],
        )
    }
    config_overrides = {
        "transcription": {
            "audio_path": str(input_video),
            "model_name": "small",
            "language": "zh",
            "initial_prompt": "这是一段中文旅游口播视频，请准确识别地名、价格、行程、目的地和口语表达。",
        },
        "speech_cleanup": {
            "profile": "balanced",
            "input_media_path": str(input_video),
            "output_media_path": str(output_video),
        },
    }

    result = run_workflow(
        registry=registry,
        module_names=["transcription", "speech_cleanup"],
        initial_artifacts=initial_artifacts,
        config_overrides=config_overrides,
    )

    plan = result.artifacts["cleanup_media_plan"]
    completed = execute_cleanup_plan(plan)
    payload = {
        "transcript_segments": [
            {"text": token.text, "start": token.start, "end": token.end}
            for token in result.artifacts["transcript"].tokens
        ],
        "removed_segments": [
            {
                "start": segment.start,
                "end": segment.end,
                "reason": segment.reason,
                "text": segment.text,
            }
            for segment in result.artifacts["removed_segments"]
        ],
        "risky_cuts": [
            {
                "start": cut.start,
                "end": cut.end,
                "reason": cut.reason,
                "details": cut.details,
            }
            for cut in result.artifacts["risky_cuts"]
        ],
        "ffmpeg_command": plan.command,
        "ffmpeg_return_code": completed.returncode,
        "output_video": str(output_video),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
