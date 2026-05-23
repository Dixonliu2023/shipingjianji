from __future__ import annotations

from dataclasses import dataclass

from .module import BaseModule
from .modules.asset_matching import AssetMatchingModule
from .modules.final_export import FinalExportModule
from .modules.montage_cut_plan import MontageCutPlanModule
from .modules.multicam_editing import MulticamEditingModule
from .modules.overlay import OverlayModule
from .modules.reference_analysis import ReferenceAnalysisModule
from .modules.reframe import ReframeModule
from .modules.script_generation import ScriptGenerationModule
from .modules.segmentation import SegmentationModule
from .modules.speech_cleanup import SpeechCleanupModule
from .modules.storyboard_generation import StoryboardGenerationModule
from .modules.subtitles import SubtitlesModule
from .modules.transcription import TranscriptionModule
from .modules.viral_attribution import ViralAttributionModule


@dataclass
class ModuleRegistry:
    _modules: dict[str, BaseModule]

    def get(self, name: str) -> BaseModule:
        return self._modules[name]

    def module_names(self) -> list[str]:
        return sorted(self._modules)


def build_registry() -> ModuleRegistry:
    modules: list[BaseModule] = [
        TranscriptionModule(),
        SpeechCleanupModule(),
        ReferenceAnalysisModule(),
        ViralAttributionModule(),
        ScriptGenerationModule(),
        StoryboardGenerationModule(),
        AssetMatchingModule(),
        MontageCutPlanModule(),
        SegmentationModule(),
        SubtitlesModule(),
        OverlayModule(),
        ReframeModule(),
        MulticamEditingModule(),
        FinalExportModule(),
    ]
    return ModuleRegistry({module.name: module for module in modules})
