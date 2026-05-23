from __future__ import annotations

from ..models import ModuleLog, MontageCutPlan, RenderPackage
from ..module import BaseModule, ModuleContext, ModuleResult
from ..rules import get_montage_rule


class FinalExportModule(BaseModule):
    name = "final_export"
    description = "Prepare a final export record."

    def run(self, context: ModuleContext) -> ModuleResult:
        notes = []
        if "reframe_package" in context.artifacts:
            notes.extend(context.artifacts["reframe_package"].notes)
        if "edit_plan" in context.artifacts:
            notes.extend(context.artifacts["edit_plan"].notes)
        outputs = {}

        brief = context.get("project_brief")
        if getattr(brief, "video_type", None) == "montage":
            rules_path = context.config.get("rules_path")
            transitions_rule = get_montage_rule("transitions", rules_path)
            effects_rule = get_montage_rule("effects", rules_path)
            rhythm_rule = get_montage_rule("rhythm_variation", rules_path)
            rhythm_plan = context.get("rhythm_plan") or _build_export_rhythm_policy(
                rhythm_rule.get("heuristics", [])
            )
            montage_cut_plan = context.get("montage_cut_plan")
            shot_timing_policy = (
                _build_shot_timing_policy(montage_cut_plan)
                if isinstance(montage_cut_plan, MontageCutPlan)
                else {"steps": [], "summary": {"timing_mode": "rule_only"}}
            )
            outputs["render_policies"] = {
                "transitions": {
                    "defaults": transitions_rule.get("defaults", []),
                    "avoid": transitions_rule.get("avoid", []),
                },
                "effects": {
                    "heuristics": effects_rule.get("heuristics", []),
                },
                "rhythm": rhythm_plan,
                "shot_timing": shot_timing_policy,
            }
            notes.append("Loaded transitions policy from YAML rules.")
            notes.append("Loaded effects policy from YAML rules.")
            notes.append("Loaded rhythm policy from YAML rules.")
            if shot_timing_policy["steps"]:
                notes.append("Loaded shot timing policy from montage cut plan.")
        package = RenderPackage(target="deliverable", status="ready_for_render", notes=notes)
        outputs["render_package"] = package
        return ModuleResult(
            outputs=outputs,
            log=ModuleLog(
                module_name=self.name,
                status="completed",
                outputs=list(outputs.keys()),
                notes=["Prepared final export placeholder."],
            ),
        )


def _build_export_rhythm_policy(heuristics: list[str]) -> dict[str, str | list[str]]:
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
        "apply_to": ["shot_timing", "beat_offsets", "peak_sections"],
    }


def _build_shot_timing_policy(montage_cut_plan: MontageCutPlan) -> dict[str, object]:
    steps = [
        {
            "beat": step.beat,
            "rhythm_bucket": step.rhythm_bucket,
            "duration_hint": step.duration_hint,
            "cut_density": step.cut_density,
            "timing_bias": _resolve_timing_bias(step.duration_hint, step.cut_density),
            "transition_hint": step.transition_hint,
        }
        for step in montage_cut_plan.steps
    ]
    return {
        "steps": steps,
        "summary": {
            "timing_mode": "montage_cut_plan",
            "dense_sections": sum(1 for step in steps if step["cut_density"] == "dense"),
            "long_hold_sections": sum(
                1 for step in steps if step["duration_hint"] == "longer_hold"
            ),
        },
    }


def _resolve_timing_bias(duration_hint: str, cut_density: str) -> str:
    if duration_hint == "longer_hold" and cut_density == "measured":
        return "linger_then_build"
    if duration_hint == "connector_hold" and cut_density == "offset":
        return "bridge_with_offset"
    if duration_hint == "short_hit" and cut_density == "dense":
        return "fast_payoff"
    return "balanced_timing"
