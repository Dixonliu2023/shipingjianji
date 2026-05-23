from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import subprocess
from typing import Any

import numpy as np

from ..models import TranscriptResult, TranscriptToken
from ..media.ffmpeg_runtime import resolve_ffmpeg_executable


def whisper_available() -> bool:
    return importlib.util.find_spec("whisper") is not None


def resolve_whisper_download_root() -> Path | None:
    configured = os.environ.get("WHISPER_MODELS_DIR")
    if configured:
        return Path(configured)
    return None


def parse_whisper_result(raw: dict[str, Any], source: str) -> TranscriptResult:
    tokens: list[TranscriptToken] = []
    for segment in raw.get("segments", []):
        text = (segment.get("text") or "").strip()
        if not text:
            continue
        tokens.append(
            TranscriptToken(
                text=text,
                start=float(segment.get("start", 0.0)),
                end=float(segment.get("end", 0.0)),
                confidence=float(segment.get("avg_logprob", 1.0)),
            )
        )
    return TranscriptResult(source=source, language=raw.get("language", "zh"), tokens=tokens)


def transcribe_with_whisper(
    audio_path: Path,
    model_name: str = "base",
    language: str | None = None,
    initial_prompt: str | None = None,
) -> TranscriptResult:
    if not whisper_available():
        raise RuntimeError("openai-whisper is not installed in the current environment.")

    ffmpeg_executable = resolve_ffmpeg_executable()
    ffmpeg_dir = str(Path(ffmpeg_executable).parent)
    os.environ["PATH"] = ffmpeg_dir + os.pathsep + os.environ.get("PATH", "")

    import whisper  # type: ignore
    import whisper.audio  # type: ignore

    whisper.audio.load_audio = _build_load_audio_with_ffmpeg(ffmpeg_executable, whisper.audio.SAMPLE_RATE)

    download_root = resolve_whisper_download_root()
    model = whisper.load_model(
        model_name,
        download_root=str(download_root) if download_root else None,
    )
    transcribe_kwargs: dict[str, Any] = {}
    if language:
        transcribe_kwargs["language"] = language
    if initial_prompt:
        transcribe_kwargs["initial_prompt"] = initial_prompt
    result = model.transcribe(str(audio_path), **transcribe_kwargs)
    return parse_whisper_result(result, source=str(audio_path))


def _build_load_audio_with_ffmpeg(ffmpeg_executable: str, sample_rate: int):
    def _load_audio(file: str, sr: int = sample_rate):
        cmd = [
            ffmpeg_executable,
            "-nostdin",
            "-threads",
            "0",
            "-i",
            file,
            "-f",
            "s16le",
            "-ac",
            "1",
            "-acodec",
            "pcm_s16le",
            "-ar",
            str(sr),
            "-",
        ]
        try:
            out = subprocess.run(cmd, capture_output=True, check=True).stdout
        except subprocess.CalledProcessError as exc:  # pragma: no cover - passthrough branch
            raise RuntimeError(f"Failed to load audio: {exc.stderr.decode()}") from exc
        return np.frombuffer(out, np.int16).flatten().astype(np.float32) / 32768.0

    return _load_audio
