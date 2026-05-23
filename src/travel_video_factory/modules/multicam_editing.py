from __future__ import annotations

from ..models import (
    CleanTimeline,
    CutCoverPlan,
    CutCoverRecommendation,
    ModuleLog,
    ProjectBrief,
    RemovedSegment,
    RenderPackage,
    RiskyCut,
    Storyboard,
)
from ..module import BaseModule, ModuleContext, ModuleResult


class MulticamEditingModule(BaseModule):
    name = "multicam_editing"
    description = "Prepare edit decisions for talking-head and multicam material."

    def run(self, context: ModuleContext) -> ModuleResult:
        brief = context.get("project_brief")
        storyboard = context.get("storyboard")
        timeline = context.get("clean_timeline")
        removed_segments = context.artifacts.get("removed_segments", [])
        risky_cuts = context.artifacts.get("risky_cuts", [])

        if getattr(brief, "video_type", None) == "montage" and isinstance(storyboard, Storyboard):
            return self._run_montage_editing(storyboard)

        if not isinstance(timeline, CleanTimeline):
            raise TypeError("clean_timeline artifact is required")
        package = RenderPackage(
            target="timeline",
            status="planned",
            notes=[f"Prepared edit plan for {len(timeline.tokens)} kept tokens."],
        )
        cut_cover_plan = self.build_cut_cover_plan(removed_segments, risky_cuts)
        return ModuleResult(
            outputs={"edit_plan": package, "cut_cover_plan": cut_cover_plan},
            log=ModuleLog(
                module_name=self.name,
                status="completed",
                outputs=["edit_plan", "cut_cover_plan"],
                notes=["Built a basic talking-head edit plan."],
            ),
        )

    def build_cut_cover_plan(
        self,
        removed_segments: list[RemovedSegment],
        risky_cuts: list[RiskyCut],
    ) -> CutCoverPlan:
        recommendations: list[CutCoverRecommendation] = []
        if risky_cuts:
            for cut in risky_cuts:
                recommendations.append(
                    CutCoverRecommendation(
                        start=cut.start,
                        end=cut.end,
                        primary_strategy="cover_with_relevant_broll",
                        fallback_strategy="scale_aroll_for_fake_second_camera",
                        reason=cut.reason,
                    )
                )
        elif removed_segments:
            for segment in removed_segments:
                recommendations.append(
                    CutCoverRecommendation(
                        start=segment.start,
                        end=segment.end,
                        primary_strategy="cover_with_relevant_broll",
                        fallback_strategy="scale_aroll_for_fake_second_camera",
                        reason=segment.reason,
                    )
                )
        return CutCoverPlan(recommendations=recommendations)

    def _run_montage_editing(self, storyboard: Storyboard) -> ModuleResult:
        bucket_sequence = [_resolve_rhythm_bucket(shot.rhythm_tag) for shot in storyboard.shots]
        package = RenderPackage(
            target="montage_timeline",
            status="planned",
            notes=[
                f"Prepared montage edit plan for {len(storyboard.shots)} shots.",
                f"Rhythm buckets: {' -> '.join(bucket_sequence)}",
            ],
        )
        pace_map = {
            "sequence": bucket_sequence,
            "build_up_count": sum(1 for bucket in bucket_sequence if bucket == "build_up"),
            "bridge_count": sum(1 for bucket in bucket_sequence if bucket == "bridge"),
            "peak_count": sum(1 for bucket in bucket_sequence if bucket == "peak"),
        }
        return ModuleResult(
            outputs={
                "edit_plan": package,
                "cut_cover_plan": CutCoverPlan(recommendations=[]),
                "pace_map": pace_map,
            },
            log=ModuleLog(
                module_name=self.name,
                status="completed",
                outputs=["edit_plan", "cut_cover_plan", "pace_map"],
                notes=["Built montage editing guidance from storyboard rhythm tags."],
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
