"""In-memory stand-in for the CAD graph. No CadQuery or LLM work per request.

A run replays a timed script of the real pipeline steps
(cad_generator -> stl_export -> validator -> repair -> ...) and ends in a
ValidationStatus, so the UI can be built against every state it will meet.
"""

import asyncio
import uuid
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Literal

from printino.cad.spec import CadSpec
from printino.state import ValidationStatus

from .mock_chat import fixture_name
from .schemas import EventStatus, RunEvent, RunStep

Scenario = Literal["repair", "printable", "review", "not_printable", "failed"]

STEP_DELAY_S = 0.9

# (step, status, message, attempt, spec_patch)
Script = list[tuple[RunStep, EventStatus, str, int, dict | None]]

BASE: Script = [
    ("spec", "done", "Spec confirmed", 0, None),
    ("generate", "running", "Building the model", 0, None),
    ("generate", "done", "Model built", 0, None),
    ("export", "running", "Making the STL file", 0, None),
    ("export", "done", "STL file made", 0, None),
    ("validate", "running", "Running print checks", 0, None),
]

REPAIR: Script = [
    ("validate", "failed", "Wall too thin (0.6 mm)", 0, None),
    ("repair", "running", "Rebuilding with a 1.2 mm wall", 1, None),
    ("repair", "repaired", "Wall too thin: 0.6 → 1.2 mm", 1, {"wall_thickness": 1.2}),
    ("export", "running", "Making the STL file again", 1, None),
    ("export", "done", "STL file made", 1, None),
    ("validate", "running", "Running print checks again", 1, None),
]

# (result, warnings, errors, chat follow-up)
OUTCOMES: dict[Scenario, tuple[ValidationStatus, list[str], list[str], str]] = {
    "repair": (
        ValidationStatus.PRINTABLE,
        [],
        [],
        "Done. The wall came out too thin to print, so I made it thicker (0.6 → 1.2 mm). "
        "You can download it now.",
    ),
    "printable": (
        ValidationStatus.PRINTABLE,
        [],
        [],
        "Done. It passed every print check first time. You can download it now.",
    ),
    "review": (
        ValidationStatus.REVIEW_REQUIRED,
        ["The top edge overhangs at 52°, so your slicer may add supports there."],
        [],
        "It's printable, with one note: the top edge overhangs at 52°, so your slicer may "
        "add supports. Download it as it is, or ask me to round that edge off.",
    ),
    "not_printable": (
        ValidationStatus.NOT_PRINTABLE,
        [],
        ["It would touch the print bed only along a thin edge, so it would tip over."],
        "I couldn't make this one printable: it would only touch the print bed along a thin "
        "edge and tip over while printing. Shall I add a flat base so it stands on the bed?",
    ),
    "failed": (
        ValidationStatus.FAILED,
        [],
        ["Something went wrong while building it."],
        "Something went wrong while building the part. Try again, or describe it a little "
        "differently and I'll have another go.",
    ),
}

DOWNLOADABLE = (ValidationStatus.PRINTABLE, ValidationStatus.REVIEW_REQUIRED)


@dataclass
class Run:
    id: str
    spec: CadSpec
    scenario: Scenario
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    result: ValidationStatus | None = None

    @property
    def fixture(self) -> str:
        return fixture_name(self.spec)


RUNS: dict[str, Run] = {}


def create_run(spec: CadSpec, scenario: Scenario = "repair") -> Run:
    run = Run(id=uuid.uuid4().hex[:8], spec=spec, scenario=scenario)
    RUNS[run.id] = run
    return run


def _script(scenario: Scenario) -> Script:
    if scenario == "failed":
        return [
            ("spec", "done", "Spec confirmed", 0, None),
            ("generate", "running", "Building the model", 0, None),
            ("generate", "failed", "Could not build it from this description", 0, None),
        ]
    return BASE + (REPAIR if scenario == "repair" else [])


async def events(run: Run, delay: float | None = None) -> AsyncIterator[RunEvent]:
    delay = STEP_DELAY_S if delay is None else delay
    seq = 0
    for step, status, message, attempt, patch in _script(run.scenario):
        yield RunEvent(
            seq=seq,
            step=step,
            status=status,
            message=message,
            attempt=attempt,
            at=datetime.now(UTC),
            spec_patch=patch,
        )
        seq += 1
        await asyncio.sleep(delay)

    result, warnings, errors, note = OUTCOMES[run.scenario]
    run.result = result
    yield RunEvent(
        seq=seq,
        step="finish",
        status="failed" if result not in DOWNLOADABLE else "done",
        message=_finish_message(result),
        at=datetime.now(UTC),
        result=result,
        warnings=warnings,
        errors=errors,
        note=note,
    )


def _finish_message(result: ValidationStatus) -> str:
    return {
        ValidationStatus.PRINTABLE: "Ready to print",
        ValidationStatus.REVIEW_REQUIRED: "Printable, with a note",
        ValidationStatus.NOT_PRINTABLE: "Not printable as described",
    }.get(result, "Something went wrong")
