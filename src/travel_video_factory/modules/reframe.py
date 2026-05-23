from __future__ import annotations

from ..models import ModuleLog, ProjectBrief, RenderPackage
from ..module import BaseModule, ModuleContext, ModuleResult


class ReframeModule(BaseModule):
    name = "reframe"
    description = "Create a reframing plan for vertical or horizontal outputs."

    def run(self, context: ModuleContext) -> ModuleResult:
        brief = context.require("project_brief")
        if not isinstance(brief, ProjectBrief):
            raise TypeError("project_brief artifact is required")
        target = "9:16" if brief.platform in {"douyin", "tiktok"} else "16:9"
        package = RenderPackage(target=target, status="planned", notes=["Reframe plan only."])
        return ModuleResult(
            outputs={"reframe_package": package},
            log=ModuleLog(
                module_name=self.name,
                status="completed",
                outputs=["reframe_package"],
                notes=[f"Prepared {target} reframing plan."],
            ),
        )
