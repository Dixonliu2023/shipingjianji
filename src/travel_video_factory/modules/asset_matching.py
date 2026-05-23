from __future__ import annotations

from ..models import AssetMatch, ModuleLog, Storyboard
from ..module import BaseModule, ModuleContext, ModuleResult
from ..rules import get_montage_rule


class AssetMatchingModule(BaseModule):
    name = "asset_matching"
    description = "Produce candidate asset matches for storyboard beats."

    def run(self, context: ModuleContext) -> ModuleResult:
        storyboard = context.require("storyboard")
        if not isinstance(storyboard, Storyboard):
            raise TypeError("storyboard artifact is required")
        brief = context.get("project_brief")
        outputs = {}
        notes = []

        if getattr(brief, "video_type", None) == "montage":
            rules_path = context.config.get("rules_path")
            match_cut_rule = get_montage_rule("match_cut", rules_path)
            dimensions = match_cut_rule.get("match_dimensions", [])
            goals = match_cut_rule.get("goals", [])
            matches = [
                AssetMatch(
                    beat=shot.beat,
                    candidates=_build_match_cut_candidates(
                        shot.visual,
                        shot.beat,
                        dimensions,
                        _resolve_rhythm_bucket(shot.rhythm_tag),
                    ),
                    missing=False,
                )
                for shot in storyboard.shots
            ]
            outputs["match_cut_plan"] = {
                "dimensions": dimensions,
                "goals": goals,
                "priority": dimensions[:2],
            }
            outputs["rhythm_match_plan"] = {
                "buckets": [
                    {
                        "beat": shot.beat,
                        "rhythm_tag": shot.rhythm_tag,
                        "rhythm_bucket": _resolve_rhythm_bucket(shot.rhythm_tag),
                    }
                    for shot in storyboard.shots
                ],
                "selection_bias": {
                    "build_up": "prefer_clean_progressive_establishing_shots",
                    "bridge": "prefer_connector_or_surprise_offset_shots",
                    "peak": "prefer_high_energy_detail_or_payoff_shots",
                },
            }
            notes.append("Loaded match-cut dimensions from YAML rules.")
            notes.append("Threaded storyboard rhythm tags into asset matching.")
        else:
            matches = [
                AssetMatch(beat=shot.beat, candidates=[f"{shot.beat}-candidate-1"], missing=False)
                for shot in storyboard.shots
            ]
            notes.append("Returned placeholder asset candidates.")

        outputs["shot_match_plan"] = matches
        return ModuleResult(
            outputs=outputs,
            log=ModuleLog(
                module_name=self.name,
                status="completed",
                outputs=list(outputs.keys()),
                notes=notes,
            ),
        )


def _build_match_cut_candidates(
    visual: str,
    beat: str,
    dimensions: list[str],
    rhythm_bucket: str,
) -> list[str]:
    if not dimensions:
        return [f"{beat}-candidate-1"]
    return [f"{visual}-{rhythm_bucket}-{dimension}-candidate" for dimension in dimensions]


def _resolve_rhythm_bucket(rhythm_tag: str) -> str:
    if rhythm_tag.startswith("build_up"):
        return "build_up"
    if rhythm_tag.startswith("peak"):
        return "peak"
    if rhythm_tag.startswith("bridge"):
        return "bridge"
    return "standard"
