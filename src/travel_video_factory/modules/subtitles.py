from __future__ import annotations

from ..models import CleanTimeline, ModuleLog, OverlayPackage, TranscriptResult
from ..module import BaseModule, ModuleContext, ModuleResult


class SubtitlesModule(BaseModule):
    name = "subtitles"
    description = "Prepare subtitle payloads from transcript or clean timeline."

    def run(self, context: ModuleContext) -> ModuleResult:
        timeline = context.artifacts.get("clean_timeline") or context.require("transcript")
        if not isinstance(timeline, (CleanTimeline, TranscriptResult)):
            raise TypeError("Expected clean_timeline or transcript artifact")
        subtitle_lines = [token.text for token in timeline.tokens]
        package = OverlayPackage(
            cards=subtitle_lines,
            subtitle_style="travel-guide-lower-third",
            position="lower-center",
            safe_margin=0.08,
            shadow=True,
            stroke=True,
        )
        return ModuleResult(
            outputs={"subtitle_package": package},
            log=ModuleLog(
                module_name=self.name,
                status="completed",
                outputs=["subtitle_package"],
                notes=["Prepared subtitle package."],
            ),
        )
