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

from travel_video_factory.adapters.whisper_adapter import resolve_whisper_download_root
from travel_video_factory.media.ffmpeg_runtime import resolve_ffmpeg_executable


def main() -> int:
    payload = {
        "ffmpeg_executable": resolve_ffmpeg_executable(),
        "whisper_models_dir": str(resolve_whisper_download_root()),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
