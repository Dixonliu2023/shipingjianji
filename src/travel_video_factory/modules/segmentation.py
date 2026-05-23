from __future__ import annotations

from ..models import ModuleLog, ProjectBrief, TranscriptResult
from ..module import BaseModule, ModuleContext, ModuleResult
from ..rules import get_montage_rule


class SegmentationModule(BaseModule):
    name = "segmentation"
    description = "Split a transcript into rough topic segments."

    def run(self, context: ModuleContext) -> ModuleResult:
        brief = context.get("project_brief")
        transcript = context.get("transcript")

        outputs = {}
        notes = []

        if isinstance(brief, ProjectBrief) and brief.video_type == "montage":
            rules_path = context.config.get("rules_path")
            music_first_rule = get_montage_rule("music_first", rules_path)
            rhythm_variation_rule = get_montage_rule("rhythm_variation", rules_path)
            transitions_rule = get_montage_rule("transitions", rules_path)
            rhythm_heuristics = rhythm_variation_rule.get("heuristics", [])
            outputs["music_first_plan"] = {
                "enabled": True,
                "beat_density": _resolve_beat_density(rhythm_heuristics),
                "selection_order": _resolve_selection_order(music_first_rule.get("heuristics", [])),
                "transition_style": _resolve_transition_style(transitions_rule.get("defaults", [])),
                "heuristics": music_first_rule.get("heuristics", []),
            }
            outputs["rhythm_plan"] = _resolve_rhythm_plan(rhythm_heuristics)
            notes.append("Loaded music-first montage plan from YAML rules.")
            notes.append("Loaded rhythm variation guidance from YAML rules.")

        if transcript is not None:
            if not isinstance(transcript, TranscriptResult):
                raise TypeError("transcript artifact must be a TranscriptResult when provided")
            outputs["segments"] = [
                {
                    "start": transcript.tokens[0].start if transcript.tokens else 0.0,
                    "end": transcript.tokens[-1].end if transcript.tokens else 0.0,
                    "label": "full_segment",
                }
            ]
            notes.append("Generated a fallback transcript segment.")

        if not outputs:
            raise TypeError("segmentation requires either a transcript or a montage project_brief")

        return ModuleResult(
            outputs=outputs,
            log=ModuleLog(
                module_name=self.name,
                status="completed",
                outputs=list(outputs.keys()),
                notes=notes,
            ),
        )


def _resolve_selection_order(heuristics: list[str]) -> list[str]:
    mapping = {
        "choose_bgm_before_visual_arrangement_when_no_clear_voiceover": "choose_bgm",
        "mark_beats_before_clip_selection": "mark_beats",
        "use_music_as_rhythm_spine": "select_shots",
    }
    order = [mapping[item] for item in heuristics if item in mapping]
    if "arrange_visual_progression" not in order:
        order.append("arrange_visual_progression")
    return order or [
        "choose_bgm",
        "mark_beats",
        "select_shots",
        "arrange_visual_progression",
    ]


def _resolve_beat_density(heuristics: list[str]) -> str:
    if (
        "use_more_regular_cuts_in_build_up" in heuristics
        and "allow_split_beats_or_early_cuts_in_peak_sections" in heuristics
    ):
        return "build_up_then_variation"
    return "steady"


def _resolve_transition_style(defaults: list[str]) -> str:
    if "use_simple_transitions" in defaults:
        return "minimal_and_motivated"
    return "editorial"


def _resolve_rhythm_plan(heuristics: list[str]) -> dict[str, str | list[str]]:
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
        "heuristics": heuristics,
    }
