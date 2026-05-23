from __future__ import annotations

from ..models import ModuleLog, ProjectBrief, ScriptDraft, ViralAttribution
from ..module import BaseModule, ModuleContext, ModuleResult


class ScriptGenerationModule(BaseModule):
    name = "script_generation"
    description = "Generate a simple script draft from project and attribution inputs."

    def run(self, context: ModuleContext) -> ModuleResult:
        brief = context.require("project_brief")
        attribution = context.require("viral_attribution")
        if not isinstance(brief, ProjectBrief) or not isinstance(attribution, ViralAttribution):
            raise TypeError("project_brief and viral_attribution artifacts are required")

        script = ScriptDraft(
            title=f"{brief.topic}值不值得去？先看这3件事",
            intro_hook=f"如果你正在考虑{brief.topic}，先别急着订，我先帮你避掉后悔点。",
            beats=[
                f"先回答{brief.audience}最关心的值不值得问题",
                "用真实体验给出场景化判断",
                "补上预算、节奏和适合人群",
            ],
            call_to_action="想看完整路线和避坑清单，评论区告诉我。",
        )
        return ModuleResult(
            outputs={"script_draft": script},
            log=ModuleLog(
                module_name=self.name,
                status="completed",
                outputs=["script_draft"],
                notes=["Created a first-pass talking-head script."],
            ),
        )
