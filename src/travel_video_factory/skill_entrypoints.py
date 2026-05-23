from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SkillEntrypoint:
    name: str
    script_name: str
    description: str


def list_entrypoints() -> dict[str, SkillEntrypoint]:
    return {
        "cleanup": SkillEntrypoint(
            name="cleanup",
            script_name="run_talking_head_cleanup.py",
            description="Transcribe, clean pauses, and export a cleaned talking-head video.",
        ),
        "transcribe": SkillEntrypoint(
            name="transcribe",
            script_name="run_talking_head_transcribe.py",
            description="Transcribe a local video and print the transcript payload.",
        ),
        "diagnose": SkillEntrypoint(
            name="diagnose",
            script_name="run_talking_head_diagnose.py",
            description="Inspect transcript quality and silence patterns for a local video.",
        ),
        "env-info": SkillEntrypoint(
            name="env-info",
            script_name="show_runtime_info.py",
            description="Show the stable Whisper and FFmpeg runtime locations.",
        ),
        "montage-cut-plan": SkillEntrypoint(
            name="montage-cut-plan",
            script_name="run_montage_cut_plan.py",
            description="Build a rhythm-aware montage cut blueprint from a montage project payload.",
        ),
        "montage-export-policy": SkillEntrypoint(
            name="montage-export-policy",
            script_name="run_montage_export_policy.py",
            description="Build final montage export policies, including shot timing density and cadence.",
        ),
    }
