from __future__ import annotations

from ..models import ModuleLog, OverlayPackage, Storyboard
from ..module import BaseModule, ModuleContext, ModuleResult


class OverlayModule(BaseModule):
    name = "overlay"
    description = "Build overlay instructions from storyboard."

    def run(self, context: ModuleContext) -> ModuleResult:
        storyboard = context.require("storyboard")
        if not isinstance(storyboard, Storyboard):
            raise TypeError("storyboard artifact is required")
        package = OverlayPackage(
            cards=[shot.overlay for shot in storyboard.shots],
            subtitle_style="travel-guide",
        )
        return ModuleResult(
            outputs={"overlay_package": package},
            log=ModuleLog(
                module_name=self.name,
                status="completed",
                outputs=["overlay_package"],
                notes=["Prepared overlay instructions."],
            ),
        )
