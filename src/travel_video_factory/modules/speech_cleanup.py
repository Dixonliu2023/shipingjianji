from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from ..media.ffmpeg_cleanup import build_cleanup_plan
from ..models import (
    CleanTimeline,
    CleanupMediaPlan,
    ModuleLog,
    RemovedSegment,
    RiskyCut,
    SpeechCleanupResult,
    TranscriptResult,
    TranscriptToken,
)
from ..module import BaseModule, ModuleContext, ModuleResult


@dataclass(frozen=True)
class CleanupProfile:
    pause_threshold: float
    filler_words: set[str]
    preserve_words: set[str]
    cluster_threshold: int
    repeated_false_start_max_duration: float


PROFILES = {
    "conservative": CleanupProfile(
        pause_threshold=0.85,
        filler_words={"嗯", "啊", "呀"},
        preserve_words={"这个"},
        cluster_threshold=4,
        repeated_false_start_max_duration=0.0,
    ),
    "balanced": CleanupProfile(
        pause_threshold=0.32,
        filler_words={"嗯", "啊", "呀", "这个", "就是"},
        preserve_words=set(),
        cluster_threshold=3,
        repeated_false_start_max_duration=0.22,
    ),
    "aggressive": CleanupProfile(
        pause_threshold=0.18,
        filler_words={"嗯", "啊", "呀", "这个", "就是", "然后"},
        preserve_words=set(),
        cluster_threshold=2,
        repeated_false_start_max_duration=0.3,
    ),
}


class SpeechCleanupModule(BaseModule):
    name = "speech_cleanup"
    description = "Remove dead air, filler words and rough starts from talking-head transcripts."

    def run(self, context: ModuleContext) -> ModuleResult:
        transcript = context.require("transcript")
        if not isinstance(transcript, TranscriptResult):
            raise TypeError("transcript artifact must be a TranscriptResult")

        profile = context.config.get("profile", "balanced")
        result = self.clean_transcript(transcript, profile=profile)
        outputs = {
            "clean_timeline": result.clean_timeline,
            "removed_segments": result.removed_segments,
            "risky_cuts": result.risky_cuts,
        }
        if context.config.get("input_media_path") and context.config.get("output_media_path"):
            plan = self.build_media_plan(
                clean_timeline=result.clean_timeline,
                removed_segments=result.removed_segments,
                input_media_path=Path(context.config["input_media_path"]),
                output_media_path=Path(context.config["output_media_path"]),
            )
            outputs["cleanup_media_plan"] = plan
        return ModuleResult(
            outputs=outputs,
            log=ModuleLog(
                module_name=self.name,
                status="completed",
                outputs=list(outputs),
                notes=[f"Cleanup profile: {profile}"],
            ),
        )

    def clean_transcript(self, transcript: TranscriptResult, profile: str) -> SpeechCleanupResult:
        if profile not in PROFILES:
            raise ValueError(f"Unknown cleanup profile: {profile}")
        spec = PROFILES[profile]
        tokens = self._mark_repeated_false_starts(transcript.tokens, spec)
        kept_tokens: list[TranscriptToken] = []
        removed_segments: list[RemovedSegment] = []
        risky_cuts: list[RiskyCut] = []
        short_cut_streak: list[RemovedSegment] = []

        previous_kept: TranscriptToken | None = None
        for token, forced_reason in tokens:
            gap = token.start - previous_kept.end if previous_kept else 0.0
            if previous_kept and gap > spec.pause_threshold:
                removed_segments.append(
                    RemovedSegment(
                        start=previous_kept.end,
                        end=token.start,
                        reason="long_pause",
                    )
                )

            normalized = token.text.strip()
            if forced_reason:
                removed = RemovedSegment(
                    start=token.start,
                    end=token.end,
                    reason=forced_reason,
                    text=normalized,
                )
                removed_segments.append(removed)
                if removed.end - removed.start <= 0.2:
                    short_cut_streak.append(removed)
                continue

            if normalized in spec.filler_words and normalized not in spec.preserve_words:
                removed = RemovedSegment(
                    start=token.start,
                    end=token.end,
                    reason="filler_word",
                    text=normalized,
                )
                removed_segments.append(removed)
                if removed.end - removed.start <= 0.2:
                    short_cut_streak.append(removed)
                continue

            if short_cut_streak and len(short_cut_streak) >= spec.cluster_threshold:
                risky_cuts.append(
                    RiskyCut(
                        start=short_cut_streak[0].start,
                        end=short_cut_streak[-1].end,
                        reason="clustered_short_cuts",
                        details="Multiple short fillers were removed in sequence.",
                    )
                )
            short_cut_streak = []

            kept_tokens.append(token)
            previous_kept = token

        if short_cut_streak and len(short_cut_streak) >= spec.cluster_threshold:
            risky_cuts.append(
                RiskyCut(
                    start=short_cut_streak[0].start,
                    end=short_cut_streak[-1].end,
                    reason="clustered_short_cuts",
                    details="Multiple short fillers were removed in sequence.",
                )
            )

        return SpeechCleanupResult(
            clean_timeline=CleanTimeline(
                source=transcript.source,
                tokens=kept_tokens,
                profile=profile,
            ),
            removed_segments=removed_segments,
            risky_cuts=risky_cuts,
        )

    def _mark_repeated_false_starts(
        self,
        tokens: list[TranscriptToken],
        spec: CleanupProfile,
    ) -> list[tuple[TranscriptToken, str | None]]:
        if spec.repeated_false_start_max_duration <= 0:
            return [(token, None) for token in tokens]

        marked: list[tuple[TranscriptToken, str | None]] = []
        index = 0
        while index < len(tokens):
            current = tokens[index]
            next_token = tokens[index + 1] if index + 1 < len(tokens) else None
            if (
                next_token
                and current.text.strip()
                and current.text.strip() == next_token.text.strip()
                and current.duration <= spec.repeated_false_start_max_duration
                and next_token.duration <= spec.repeated_false_start_max_duration
            ):
                marked.append((current, "repeated_false_start"))
                marked.append((next_token, "repeated_false_start"))
                index += 2
                continue

            marked.append((current, None))
            index += 1
        return marked

    def build_media_plan(
        self,
        clean_timeline: CleanTimeline,
        removed_segments: list[RemovedSegment],
        input_media_path: Path,
        output_media_path: Path,
    ) -> CleanupMediaPlan:
        return build_cleanup_plan(
            input_path=input_media_path,
            output_path=output_media_path,
            clean_timeline=clean_timeline,
            removed_segments=removed_segments,
        )
