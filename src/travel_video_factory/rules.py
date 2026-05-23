from __future__ import annotations

from functools import lru_cache
import os
from pathlib import Path
from typing import Any

import yaml


DEFAULT_RULES = {
    "douyin": ["open_with_outcome", "fast_pacing", "frequent_visual_change"],
    "tiktok": ["open_with_curiosity", "short_caption_chunks", "fast_pacing"],
    "bilibili": ["trust_building_intro", "context_before_offer", "chapter_rhythm"],
}

DEFAULT_SKILL_RULES_DIR = (
    Path(os.environ.get("USERPROFILE", "C:/Users/Administrator"))
    / ".codex"
    / "skills"
    / "travel-video-factory"
    / "references"
)


def resolve_rules(
    platform: str,
    video_type: str | None = None,
    rules_path: str | Path | None = None,
) -> list[str]:
    rules = list(DEFAULT_RULES.get(platform, ["general_clarity"]))
    if video_type == "montage":
        montage_rules = load_montage_rules(rules_path)
        rules.extend(montage_rules.get("priorities", {}).get("immediate", []))
    return rules


def resolve_montage_rules_path(path: str | Path | None = None) -> Path:
    if path is not None:
        resolved = Path(path).expanduser().resolve()
        if not resolved.exists():
            raise FileNotFoundError(f"Montage rules file not found: {resolved}")
        return resolved

    env_dir = os.environ.get("TVF_RULES_DIR")
    if env_dir:
        candidate = Path(env_dir).expanduser() / "montage-rules.yaml"
        if candidate.exists():
            return candidate.resolve()

    default_candidate = DEFAULT_SKILL_RULES_DIR / "montage-rules.yaml"
    if default_candidate.exists():
        return default_candidate.resolve()

    raise FileNotFoundError(
        "Could not locate montage-rules.yaml. "
        "Set TVF_RULES_DIR or pass a rules_path explicitly."
    )


@lru_cache(maxsize=8)
def _load_yaml_rules(resolved_path: str) -> dict[str, Any]:
    path = Path(resolved_path)
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Rules file must contain a top-level mapping: {path}")
    return data


def load_montage_rules(path: str | Path | None = None) -> dict[str, Any]:
    resolved = resolve_montage_rules_path(path)
    return _load_yaml_rules(str(resolved))


def get_montage_rule(
    rule_name: str,
    path: str | Path | None = None,
) -> dict[str, Any]:
    rules = load_montage_rules(path)
    rule = rules.get("rules", {}).get(rule_name, {})
    if not isinstance(rule, dict):
        raise ValueError(f"Montage rule {rule_name!r} must be a mapping")
    return rule
