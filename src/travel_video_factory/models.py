from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class TranscriptToken:
    text: str
    start: float
    end: float
    confidence: float = 1.0

    @property
    def duration(self) -> float:
        return max(0.0, self.end - self.start)


@dataclass(slots=True)
class TranscriptResult:
    source: str
    tokens: list[TranscriptToken]
    language: str = "zh"


@dataclass(slots=True)
class RemovedSegment:
    start: float
    end: float
    reason: str
    text: str = ""


@dataclass(slots=True)
class RiskyCut:
    start: float
    end: float
    reason: str
    details: str


@dataclass(slots=True)
class CleanTimeline:
    source: str
    tokens: list[TranscriptToken]
    profile: str


@dataclass(slots=True)
class SpeechCleanupResult:
    clean_timeline: CleanTimeline
    removed_segments: list[RemovedSegment]
    risky_cuts: list[RiskyCut]


@dataclass(slots=True)
class ProjectBrief:
    topic: str
    platform: str
    video_type: str
    audience: str
    goals: list[str]
    tone: str = "trusted guide"


@dataclass(slots=True)
class AnalysisReport:
    topic: str
    hook_summary: str
    structure_summary: str
    pacing_summary: str
    subtitle_style: str
    highlight_moments: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ViralAttribution:
    hook_type: str
    audience_pain_point: str
    retention_drivers: list[str]
    rules_applied: list[str]


@dataclass(slots=True)
class ScriptDraft:
    title: str
    intro_hook: str
    beats: list[str]
    call_to_action: str


@dataclass(slots=True)
class StoryboardShot:
    beat: str
    visual: str
    overlay: str
    rhythm_tag: str = "standard"
    transition_hint: str = "motivated_cut"


@dataclass(slots=True)
class Storyboard:
    platform: str
    shots: list[StoryboardShot]


@dataclass(slots=True)
class AssetMatch:
    beat: str
    candidates: list[str]
    missing: bool = False


@dataclass(slots=True)
class OverlayPackage:
    cards: list[str]
    subtitle_style: str
    position: str = "lower-center"
    safe_margin: float = 0.08
    shadow: bool = True
    stroke: bool = True


@dataclass(slots=True)
class RenderPackage:
    target: str
    status: str
    notes: list[str] = field(default_factory=list)


@dataclass(slots=True)
class MontageCutStep:
    beat: str
    visual: str
    rhythm_tag: str
    rhythm_bucket: str
    duration_hint: str
    cut_density: str
    transition_hint: str
    asset_bias: str


@dataclass(slots=True)
class MontageCutPlan:
    steps: list[MontageCutStep]
    summary: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class CutCoverRecommendation:
    start: float
    end: float
    primary_strategy: str
    fallback_strategy: str
    reason: str


@dataclass(slots=True)
class CutCoverPlan:
    recommendations: list[CutCoverRecommendation]


@dataclass(slots=True)
class CleanupMediaPlan:
    input_path: Path
    output_path: Path
    keep_ranges: list[tuple[float, float]]
    filter_complex: str
    command: list[str]


@dataclass(slots=True)
class ModuleLog:
    module_name: str
    status: str
    outputs: list[str]
    notes: list[str] = field(default_factory=list)


@dataclass(slots=True)
class WorkflowResult:
    artifacts: dict[str, Any]
    logs: list[ModuleLog]
