from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import shutil


def ffmpeg_available() -> bool:
    try:
        return Path(resolve_ffmpeg_executable()).exists()
    except RuntimeError:
        return False


def resolve_ffmpeg_executable() -> str:
    env_override = os.environ.get("TVF_FFMPEG_EXE")
    if env_override and Path(env_override).exists():
        return env_override

    from_path = shutil.which("ffmpeg")
    if from_path:
        return from_path

    if importlib.util.find_spec("imageio_ffmpeg") is None:
        raise RuntimeError("imageio-ffmpeg is not installed in the current environment.")
    from imageio_ffmpeg import get_ffmpeg_exe  # type: ignore

    return get_ffmpeg_exe()
