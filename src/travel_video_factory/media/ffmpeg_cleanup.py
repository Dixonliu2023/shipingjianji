from __future__ import annotations

from pathlib import Path
import subprocess

from .ffmpeg_runtime import resolve_ffmpeg_executable
from ..models import CleanTimeline, CleanupMediaPlan, RemovedSegment


def build_cleanup_plan(
    input_path: Path,
    output_path: Path,
    clean_timeline: CleanTimeline,
    removed_segments: list[RemovedSegment],
) -> CleanupMediaPlan:
    keep_ranges = _build_keep_ranges(clean_timeline, removed_segments)
    filter_complex = _build_filter_complex(keep_ranges)
    command = [
        resolve_ffmpeg_executable(),
        "-y",
        "-i",
        str(input_path),
        "-filter_complex",
        filter_complex,
        "-map",
        "[vout]",
        "-map",
        "[aout]",
        str(output_path),
    ]
    return CleanupMediaPlan(
        input_path=input_path,
        output_path=output_path,
        keep_ranges=keep_ranges,
        filter_complex=filter_complex,
        command=command,
    )


def execute_cleanup_plan(plan: CleanupMediaPlan) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        plan.command,
        check=True,
        capture_output=True,
        text=True,
    )


def _build_keep_ranges(
    clean_timeline: CleanTimeline,
    removed_segments: list[RemovedSegment],
) -> list[tuple[float, float]]:
    if not clean_timeline.tokens:
        return []
    ranges: list[tuple[float, float]] = []
    current_start = clean_timeline.tokens[0].start
    current_end = clean_timeline.tokens[0].end
    for token in clean_timeline.tokens[1:]:
        if any(abs(segment.start - current_end) < 1e-6 and abs(segment.end - token.start) < 1e-6 for segment in removed_segments):
            ranges.append((current_start, current_end))
            current_start = token.start
            current_end = token.end
        else:
            current_end = token.end
    ranges.append((current_start, current_end))
    return ranges


def _build_filter_complex(keep_ranges: list[tuple[float, float]]) -> str:
    if not keep_ranges:
        raise ValueError("Cannot build cleanup plan without keep ranges.")
    parts: list[str] = []
    video_concat_inputs: list[str] = []
    audio_labels: list[str] = []
    for index, (start, end) in enumerate(keep_ranges):
        parts.append(
            f"[0:v]trim=start={start}:end={end},setpts=PTS-STARTPTS[v{index}]"
        )
        parts.append(
            f"[0:a]atrim=start={start}:end={end},asetpts=PTS-STARTPTS[a{index}]"
        )
        video_concat_inputs.append(f"[v{index}]")
        audio_labels.append(f"a{index}")

    parts.append(
        "".join(video_concat_inputs) + f"concat=n={len(keep_ranges)}:v=1:a=0[vout]"
    )

    if len(audio_labels) == 1:
        parts.append(f"[{audio_labels[0]}]anull[aout]")
    else:
        current_label = audio_labels[0]
        for fade_index, next_label in enumerate(audio_labels[1:], start=1):
            output_label = "aout" if fade_index == len(audio_labels) - 1 else f"amix{fade_index}"
            parts.append(f"[{current_label}][{next_label}]acrossfade=d=0.04:c1=tri:c2=tri[{output_label}]")
            current_label = output_label
    return ";".join(parts)
