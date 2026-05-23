from __future__ import annotations

import argparse
import os
import runpy
import sys
from pathlib import Path


STABLE_ROOT = Path(r"C:\Tools\travel-video-factory")
SKILL_ROOT = Path(__file__).resolve().parents[1]
LOCAL_APP_ROOT = SKILL_ROOT
LOCAL_APP_SRC = LOCAL_APP_ROOT / "src"
LOCAL_DEMO_SCRIPT = LOCAL_APP_ROOT / "run_talking_head_demo.py"
APP_ROOT = LOCAL_APP_ROOT if LOCAL_APP_SRC.exists() else STABLE_ROOT / "app"
APP_SRC = LOCAL_APP_SRC if LOCAL_APP_SRC.exists() else APP_ROOT / "src"
DEMO_SCRIPT = LOCAL_DEMO_SCRIPT if LOCAL_DEMO_SCRIPT.exists() else APP_ROOT / "run_talking_head_demo.py"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the stable Travel Video Factory talking-head cleanup pipeline."
    )
    parser.add_argument("input_video")
    parser.add_argument("output_video")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    os.environ.setdefault("TVF_FFMPEG_EXE", r"C:\Tools\ffmpeg\bin\ffmpeg.exe")
    os.environ.setdefault("WHISPER_MODELS_DIR", r"C:\Tools\whisper-models")

    if not APP_SRC.exists():
        raise SystemExit(f"Stable app source not found: {APP_SRC}")
    if not DEMO_SCRIPT.exists():
        raise SystemExit(f"Stable demo script not found: {DEMO_SCRIPT}")
    sys.path.insert(0, str(APP_SRC))
    sys.argv = [str(DEMO_SCRIPT), args.input_video, args.output_video]
    runpy.run_path(str(DEMO_SCRIPT), run_name="__main__")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
