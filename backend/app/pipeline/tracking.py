from __future__ import annotations

from datetime import datetime

from .types import PipelineState, StepName, StepState, StepStatus


class PipelineLogger:
    def __init__(self) -> None:
        self.events: list[dict[str, str]] = []

    def log(self, step: StepName, message: str) -> None:
        self.events.append(
            {
                "timestamp": datetime.utcnow().isoformat(),
                "step": step.value,
                "message": message,
            }
        )


class StepTracker:
    def __init__(self, state: PipelineState) -> None:
        self.state = state
        self.index = {s.name: s for s in state.step_states}

    def ensure_step(self, name: StepName) -> StepState:
        if name not in self.index:
            step = StepState(name=name)
            self.state.step_states.append(step)
            self.index[name] = step
        return self.index[name]

    def start(self, name: StepName) -> None:
        step = self.ensure_step(name)
        step.status = StepStatus.RUNNING
        step.started_at = datetime.utcnow()

    def complete(self, name: StepName) -> None:
        step = self.ensure_step(name)
        step.status = StepStatus.COMPLETED
        step.finished_at = datetime.utcnow()

    def fail(self, name: StepName, error: str) -> None:
        step = self.ensure_step(name)
        step.status = StepStatus.FAILED
        step.error = error
        step.finished_at = datetime.utcnow()
