from __future__ import annotations

from ..models import AnalysisReport, ModuleLog, ProjectBrief, TranscriptResult
from ..module import BaseModule, ModuleContext, ModuleResult


class ReferenceAnalysisModule(BaseModule):
    name = "reference_analysis"
    description = "Create a structured summary from a transcript and project brief."

    def run(self, context: ModuleContext) -> ModuleResult:
        brief = context.require("project_brief")
        transcript = context.require("transcript")
        if not isinstance(brief, ProjectBrief) or not isinstance(transcript, TranscriptResult):
            raise TypeError("project_brief and transcript artifacts are required")

        token_text = "".join(token.text for token in transcript.tokens[:8])
        report = AnalysisReport(
            topic=brief.topic,
            hook_summary=f"Open with a direct travel promise around {brief.topic}.",
            structure_summary=f"Current transcript starts with: {token_text}",
            pacing_summary="Talking-head rhythm with quick visual support every 2-4 seconds.",
            subtitle_style="Large center subtitles for short video, lighter lower third for long form.",
            highlight_moments=[brief.goals[0]] if brief.goals else [],
        )
        return ModuleResult(
            outputs={"analysis_report": report},
            log=ModuleLog(
                module_name=self.name,
                status="completed",
                outputs=["analysis_report"],
                notes=["Generated lightweight analysis scaffold."],
            ),
        )
