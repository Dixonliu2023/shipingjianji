from __future__ import annotations

from pathlib import Path

from ..adapters.whisper_adapter import transcribe_with_whisper, whisper_available
from ..models import ModuleLog, TranscriptResult
from ..module import BaseModule, ModuleContext, ModuleResult


class TranscriptionModule(BaseModule):
    name = "transcription"
    description = "Normalize or accept existing transcript artifacts."

    def run(self, context: ModuleContext) -> ModuleResult:
        transcript = context.artifacts.get("transcript")
        if transcript is None:
            audio_path = context.config.get("audio_path")
            if not audio_path:
                raise KeyError("Missing transcript artifact and audio_path config.")
            model_name = context.config.get("model_name", "base")
            language = context.config.get("language")
            initial_prompt = context.config.get("initial_prompt")
            transcript = transcribe_with_whisper(
                Path(audio_path),
                model_name=model_name,
                language=language,
                initial_prompt=initial_prompt,
            )
            note = f"Generated transcript with Whisper model '{model_name}'."
            if language:
                note += f" Forced language: {language}."
        else:
            if not isinstance(transcript, TranscriptResult):
                raise TypeError("transcript artifact must be a TranscriptResult")
            note = "Accepted precomputed transcript result."
        return ModuleResult(
            outputs={"transcript": transcript},
            log=ModuleLog(
                module_name=self.name,
                status="completed",
                outputs=["transcript"],
                notes=[note, f"whisper_available={whisper_available()}"],
            ),
        )
