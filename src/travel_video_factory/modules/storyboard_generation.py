from __future__ import annotations

from ..models import ModuleLog, ProjectBrief, ScriptDraft, Storyboard, StoryboardShot
from ..module import BaseModule, ModuleContext, ModuleResult
from ..rules import get_montage_rule


class StoryboardGenerationModule(BaseModule):
    name = "storyboard_generation"
    description = "Turn beats into basic visual instructions for platform output."

    def run(self, context: ModuleContext) -> ModuleResult:
        brief = context.require("project_brief")
        script = context.require("script_draft")
        if not isinstance(brief, ProjectBrief) or not isinstance(script, ScriptDraft):
            raise TypeError("project_brief and script_draft artifacts are required")

        shots = []
        if brief.video_type == "montage":
            rules_path = context.config.get("rules_path")
            shot_progression_rule = get_montage_rule("shot_progression", rules_path)
            transitions_rule = get_montage_rule("transitions", rules_path)
            rhythm_plan = context.get("rhythm_plan") or _build_storyboard_rhythm_plan(
                get_montage_rule("rhythm_variation", rules_path).get("heuristics", [])
            )
            progression = _resolve_progression_pattern(
                shot_progression_rule.get("default_patterns", [])
            )
            transition_hint = _resolve_transition_hint(transitions_rule.get("defaults", []))
            for index, beat in enumerate(script.beats):
                visual = progression[min(index, len(progression) - 1)]
                shots.append(
                    StoryboardShot(
                        beat=beat,
                        visual=visual,
                        overlay="Keep text light and let the music and visuals carry the scene.",
                        rhythm_tag=_resolve_rhythm_tag(
                            index=index,
                            total=len(script.beats),
                            rhythm_plan=rhythm_plan,
                        ),
                        transition_hint=transition_hint,
                    )
                )
            notes = [
                f"Loaded montage shot progression from YAML rules: {' -> '.join(progression)}.",
                "Applied rhythm tags to storyboard shots.",
            ]
        else:
            for beat in script.beats:
                shots.append(
                    StoryboardShot(
                        beat=beat,
                        visual=f"Show presenter plus scenic support for: {beat}",
                        overlay="Add route card or key takeaway card when needed.",
                    )
                )
            notes = ["Generated storyboard placeholders from script beats."]
        storyboard = Storyboard(platform=brief.platform, shots=shots)
        return ModuleResult(
            outputs={"storyboard": storyboard},
            log=ModuleLog(
                module_name=self.name,
                status="completed",
                outputs=["storyboard"],
                notes=notes,
            ),
        )


def _resolve_progression_pattern(default_patterns: list[str]) -> list[str]:
    if "wide_to_medium_to_close" in default_patterns:
        return ["wide_environment", "medium_context", "close_detail"]
    if "environment_to_person_to_detail" in default_patterns:
        return ["wide_environment", "person_anchor", "close_detail"]
    return ["wide_environment", "medium_context", "close_detail"]


def _build_storyboard_rhythm_plan(heuristics: list[str]) -> dict[str, str]:
    return {
        "build_up_cadence": (
            "regular"
            if "use_more_regular_cuts_in_build_up" in heuristics
            else "adaptive"
        ),
        "peak_cadence": (
            "split_or_early"
            if "allow_split_beats_or_early_cuts_in_peak_sections" in heuristics
            else "steady"
        ),
        "strong_beat_policy": (
            "vary_from_strong_beats"
            if "avoid_all_cuts_on_strong_beats" in heuristics
            else "strong_beats_allowed"
        ),
        "surprise_policy": (
            "preserve_surprise"
            if "preserve_surprise_in_high_energy_sections" in heuristics
            else "predictable"
        ),
    }


def _resolve_rhythm_tag(index: int, total: int, rhythm_plan: dict[str, str]) -> str:
    if total <= 1:
        return "steady_anchor"
    last_index = total - 1
    if index == 0:
        return f"build_up_{rhythm_plan.get('build_up_cadence', 'adaptive')}"
    if index == last_index:
        return f"peak_{rhythm_plan.get('peak_cadence', 'steady')}"
    surprise = rhythm_plan.get("surprise_policy", "predictable")
    if surprise == "preserve_surprise":
        return "bridge_surprise_offset"
    return "bridge_standard"


def _resolve_transition_hint(defaults: list[str]) -> str:
    if "apply_only_on_major_section_shift" in defaults:
        return "major_shift_only"
    if "apply_on_emotional_or_spatial_change" in defaults:
        return "emotion_or_space_change"
    return "motivated_cut"
