from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .models import ModuleLog


@dataclass(slots=True)
class ModuleContext:
    artifacts: dict[str, Any]
    config: dict[str, Any] = field(default_factory=dict)

    def get(self, name: str, default: Any = None) -> Any:
        return self.artifacts.get(name, default)

    def require(self, name: str) -> Any:
        if name not in self.artifacts:
            raise KeyError(f"Missing required artifact: {name}")
        return self.artifacts[name]


@dataclass(slots=True)
class ModuleResult:
    outputs: dict[str, Any]
    log: ModuleLog


class BaseModule:
    name = "base"
    description = ""

    def run(self, context: ModuleContext) -> ModuleResult:
        raise NotImplementedError
