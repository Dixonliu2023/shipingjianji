from __future__ import annotations

from typing import Any

from .models import WorkflowResult
from .module import ModuleContext
from .registry import ModuleRegistry


def run_workflow(
    registry: ModuleRegistry,
    module_names: list[str],
    initial_artifacts: dict[str, Any] | None = None,
    config_overrides: dict[str, dict[str, Any]] | None = None,
) -> WorkflowResult:
    artifacts = dict(initial_artifacts or {})
    logs = []
    for module_name in module_names:
        module = registry.get(module_name)
        context = ModuleContext(
            artifacts=artifacts,
            config=(config_overrides or {}).get(module_name, {}),
        )
        result = module.run(context)
        artifacts.update(result.outputs)
        logs.append(result.log)
    return WorkflowResult(artifacts=artifacts, logs=logs)
