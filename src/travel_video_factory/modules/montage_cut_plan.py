from __future__ import annotations

from ..models import ModuleLog, MontageCutPlan, MontageCutStep, Storyboard
from ..module import BaseModule, ModuleContext, ModuleResult


class MontageCutPlanModule(BaseModule):
    name = "montage_cut_plan"
    description = "Build a rhythm-aware montage cut blueprint from storyboard shots."

    def run(self, context: ModuleContext) -> ModuleResult:
        storyboard = context.require("storyboard")
        if not isinstance(storyboard, Storyboard):
            raise TypeError("storyboard artifact is required")

        rhythm_match_plan = context.get("rhythm_match_plan", {})
        selection_bias = rhythm_match_plan.get("selection_bias", {})

        steps = [
            MontageCutStep(
                beat=shot.beat,
                visual=shot.visual,
                rhythm_tag=shot.rhythm_tag,
                rhythm_bucket=_resolve_rhythm_bucket(shot.rhythm_tag),
                duration_hint=_resolve_duration_hint(shot.rhythm_tag),
                cut_density=_resolve_cut_density(shot.rhythm_tag),
                transition_hint=shot.transition_hint,
                asset_bias=_resolve_asset_bias(shot.rhythm_tag, selection_bias),
            )
            for shot in storyboard.shots
        ]

        plan = MontageCutPlan(
            steps=steps,
            summary={
                "shot_count": len(steps),
                "rhythm_flow": [step.rhythm_bucket for step in steps],
                "peak_count": sum(1 for step in steps if step.rhythm_bucket == "peak"),
            },
        )
        return ModuleResult(
            outputs={"montage_cut_plan": plan},
            log=ModuleLog(
                module_name=self.name,
                status="completed",
                outputs=["montage_cut_plan"],
                notes=["Built a rhythm-aware montage cut blueprint."],
            ),
        )


def _resolve_rhythm_bucket(rhythm_tag: str) -> str:
    if rhythm_tag.startswith("build_up"):
        return "build_up"
    if rhythm_tag.startswith("bridge"):
        return "bridge"
    if rhythm_tag.startswith("peak"):
        return "peak"
    return "standard"


def _resolve_duration_hint(rhythm_tag: str) -> str:
    bucket = _resolve_rhythm_bucket(rhythm_tag)
    if bucket == "build_up":
        return "longer_hold"
    if bucket == "bridge":
        return "connector_hold"
    if bucket == "peak":
        return "short_hit"
    return "balanced_hold"


def _resolve_cut_density(rhythm_tag: str) -> str:
    bucket = _resolve_rhythm_bucket(rhythm_tag)
    if bucket == "build_up":
        return "measured"
    if bucket == "bridge":
        return "offset"
    if bucket == "peak":
        return "dense"
    return "balanced"


def _resolve_asset_bias(rhythm_tag: str, selection_bias: dict[str, str]) -> str:
    bucket = _resolve_rhythm_bucket(rhythm_tag)
    return selection_bias.get(bucket, "prefer_story_supporting_shots")
