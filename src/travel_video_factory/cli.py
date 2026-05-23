from __future__ import annotations

import argparse
from dataclasses import asdict, is_dataclass
import json
from pathlib import Path
from typing import Any

from .models import (
    AnalysisReport,
    AssetMatch,
    CleanTimeline,
    CutCoverPlan,
    CutCoverRecommendation,
    ModuleLog,
    MontageCutPlan,
    MontageCutStep,
    OverlayPackage,
    ProjectBrief,
    RemovedSegment,
    RenderPackage,
    RiskyCut,
    ScriptDraft,
    Storyboard,
    StoryboardShot,
    TranscriptResult,
    TranscriptToken,
    ViralAttribution,
)
from .registry import build_registry
from .workflows import run_workflow


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="travel-video-factory")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_module = subparsers.add_parser("run-module")
    run_module.add_argument("module_name")
    run_module.add_argument("--input", type=Path, required=True)
    run_module.add_argument("--config", type=Path)

    run_workflow_parser = subparsers.add_parser("run-workflow")
    run_workflow_parser.add_argument("modules", nargs="+")
    run_workflow_parser.add_argument("--input", type=Path, required=True)
    run_workflow_parser.add_argument("--config", type=Path)
    return parser


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    registry = build_registry()
    initial_artifacts = hydrate_artifacts(_load_json(args.input))
    config = _load_json(args.config) if getattr(args, "config", None) else {}

    if args.command == "run-module":
        result = run_workflow(
            registry=registry,
            module_names=[args.module_name],
            initial_artifacts=initial_artifacts,
            config_overrides={args.module_name: config},
        )
    else:
        result = run_workflow(
            registry=registry,
            module_names=args.modules,
            initial_artifacts=initial_artifacts,
            config_overrides=config,
        )

    print(json.dumps(serialize_artifacts(result.artifacts), ensure_ascii=False, indent=2))


def hydrate_artifacts(raw: dict[str, Any]) -> dict[str, Any]:
    hydrated = dict(raw)
    if "project_brief" in hydrated and isinstance(hydrated["project_brief"], dict):
        hydrated["project_brief"] = ProjectBrief(**hydrated["project_brief"])
    if "transcript" in hydrated and isinstance(hydrated["transcript"], dict):
        transcript = hydrated["transcript"]
        hydrated["transcript"] = TranscriptResult(
            source=transcript["source"],
            language=transcript.get("language", "zh"),
            tokens=[TranscriptToken(**token) for token in transcript.get("tokens", [])],
        )
    if "clean_timeline" in hydrated and isinstance(hydrated["clean_timeline"], dict):
        timeline = hydrated["clean_timeline"]
        hydrated["clean_timeline"] = CleanTimeline(
            source=timeline["source"],
            profile=timeline["profile"],
            tokens=[TranscriptToken(**token) for token in timeline.get("tokens", [])],
        )
    if "removed_segments" in hydrated and isinstance(hydrated["removed_segments"], list):
        hydrated["removed_segments"] = [
            segment if isinstance(segment, RemovedSegment) else RemovedSegment(**segment)
            for segment in hydrated["removed_segments"]
        ]
    if "risky_cuts" in hydrated and isinstance(hydrated["risky_cuts"], list):
        hydrated["risky_cuts"] = [
            cut if isinstance(cut, RiskyCut) else RiskyCut(**cut)
            for cut in hydrated["risky_cuts"]
        ]
    if "analysis_report" in hydrated and isinstance(hydrated["analysis_report"], dict):
        hydrated["analysis_report"] = AnalysisReport(**hydrated["analysis_report"])
    if "viral_attribution" in hydrated and isinstance(hydrated["viral_attribution"], dict):
        hydrated["viral_attribution"] = ViralAttribution(**hydrated["viral_attribution"])
    if "script_draft" in hydrated and isinstance(hydrated["script_draft"], dict):
        hydrated["script_draft"] = ScriptDraft(**hydrated["script_draft"])
    if "storyboard" in hydrated and isinstance(hydrated["storyboard"], dict):
        storyboard = hydrated["storyboard"]
        hydrated["storyboard"] = Storyboard(
            platform=storyboard["platform"],
            shots=[
                shot if isinstance(shot, StoryboardShot) else StoryboardShot(**shot)
                for shot in storyboard.get("shots", [])
            ],
        )
    if "shot_match_plan" in hydrated and isinstance(hydrated["shot_match_plan"], list):
        hydrated["shot_match_plan"] = [
            match if isinstance(match, AssetMatch) else AssetMatch(**match)
            for match in hydrated["shot_match_plan"]
        ]
    if "overlay_package" in hydrated and isinstance(hydrated["overlay_package"], dict):
        hydrated["overlay_package"] = OverlayPackage(**hydrated["overlay_package"])
    if "render_package" in hydrated and isinstance(hydrated["render_package"], dict):
        hydrated["render_package"] = RenderPackage(**hydrated["render_package"])
    if "montage_cut_plan" in hydrated and isinstance(hydrated["montage_cut_plan"], dict):
        plan = hydrated["montage_cut_plan"]
        hydrated["montage_cut_plan"] = MontageCutPlan(
            steps=[
                step if isinstance(step, MontageCutStep) else MontageCutStep(**step)
                for step in plan.get("steps", [])
            ],
            summary=plan.get("summary", {}),
        )
    if "cut_cover_plan" in hydrated and isinstance(hydrated["cut_cover_plan"], dict):
        plan = hydrated["cut_cover_plan"]
        hydrated["cut_cover_plan"] = CutCoverPlan(
            recommendations=[
                item
                if isinstance(item, CutCoverRecommendation)
                else CutCoverRecommendation(**item)
                for item in plan.get("recommendations", [])
            ]
        )
    if "logs" in hydrated and isinstance(hydrated["logs"], list):
        hydrated["logs"] = [
            log if isinstance(log, ModuleLog) else ModuleLog(**log)
            for log in hydrated["logs"]
        ]
    return hydrated


def serialize_artifacts(artifacts: dict[str, Any]) -> dict[str, Any]:
    return _serialize(artifacts)


def _serialize(value: Any) -> Any:
    if is_dataclass(value):
        return {k: _serialize(v) for k, v in asdict(value).items()}
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {k: _serialize(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_serialize(item) for item in value]
    return value
