from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path


STABLE_ROOT = Path(r"C:\Tools\travel-video-factory")
SKILL_ROOT = Path(__file__).resolve().parents[1]
LOCAL_APP_SRC = SKILL_ROOT / "src"
APP_SRC = LOCAL_APP_SRC if LOCAL_APP_SRC.exists() else STABLE_ROOT / "app" / "src"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Build final montage export policies from a travel-video-factory JSON payload."
    )
    parser.add_argument("input_json", type=Path)
    parser.add_argument("--output", type=Path)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    os.environ.setdefault("TVF_FFMPEG_EXE", r"C:\Tools\ffmpeg\bin\ffmpeg.exe")
    os.environ.setdefault("WHISPER_MODELS_DIR", r"C:\Tools\whisper-models")

    if not APP_SRC.exists():
        raise SystemExit(f"Stable app source not found: {APP_SRC}")

    sys.path.insert(0, str(APP_SRC))

    from travel_video_factory.cli import hydrate_artifacts, serialize_artifacts
    from travel_video_factory.registry import build_registry
    from travel_video_factory.workflows import run_workflow

    payload = json.loads(args.input_json.read_text(encoding="utf-8-sig"))
    artifacts = hydrate_artifacts(payload)

    modules: list[str] = []
    if "rhythm_plan" not in artifacts and artifacts.get("project_brief") is not None:
        modules.append("segmentation")
    if "storyboard" not in artifacts and "script_draft" in artifacts:
        modules.append("storyboard_generation")
    if "montage_cut_plan" not in artifacts:
        if "rhythm_match_plan" not in artifacts and (
            "storyboard" in artifacts or "storyboard_generation" in modules
        ):
            modules.append("asset_matching")
        modules.append("montage_cut_plan")
    modules.append("final_export")

    result = run_workflow(
        registry=build_registry(),
        module_names=modules,
        initial_artifacts=artifacts,
        config_overrides={},
    )
    serialized = serialize_artifacts(result.artifacts)
    output_text = json.dumps(serialized, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(output_text, encoding="utf-8")
    else:
        print(output_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
