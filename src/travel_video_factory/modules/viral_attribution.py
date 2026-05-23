from __future__ import annotations

from ..models import AnalysisReport, ModuleLog, ProjectBrief, ViralAttribution
from ..module import BaseModule, ModuleContext, ModuleResult
from ..rules import resolve_rules


class ViralAttributionModule(BaseModule):
    name = "viral_attribution"
    description = "Apply starter platform rules to a lightweight viral attribution result."

    def run(self, context: ModuleContext) -> ModuleResult:
        report = context.require("analysis_report")
        brief = context.require("project_brief")
        if not isinstance(report, AnalysisReport) or not isinstance(brief, ProjectBrief):
            raise TypeError("analysis_report and project_brief artifacts are required")

        rules = resolve_rules(brief.platform)
        attribution = ViralAttribution(
            hook_type="travel_outcome_hook",
            audience_pain_point=f"{brief.audience} wants a low-regret decision path.",
            retention_drivers=[
                "promise clarity",
                "frequent scenic proof",
                "practical trip detail density",
            ],
            rules_applied=rules,
        )
        return ModuleResult(
            outputs={"viral_attribution": attribution},
            log=ModuleLog(
                module_name=self.name,
                status="completed",
                outputs=["viral_attribution"],
                notes=[f"Applied {len(rules)} starter rules."],
            ),
        )
