"""API models for the Printino MVP.

The chat's final output is the real ``printino.cad.spec.CadSpec``; it is imported, never
copied, so the mocked API cannot drift from the contract the CAD graph consumes.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from printino.cad.spec import CadSpec
from printino.state import ValidationStatus


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class ChatTurnRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1)


class ChatTurnResponse(BaseModel):
    reply: str
    # Set once the chat has enough to describe a part; the user still confirms it.
    draft_spec: CadSpec | None = None


class RunCreated(BaseModel):
    run_id: str


RunStep = Literal["spec", "generate", "export", "validate", "repair", "finish"]
EventStatus = Literal["running", "done", "failed", "repaired"]


class RunEvent(BaseModel):
    seq: int
    step: RunStep
    status: EventStatus
    message: str
    attempt: int = 0
    at: datetime
    # Only on the final "finish" event.
    result: ValidationStatus | None = None
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    # Set on a repair: the CadSpec fields the repair changed, with their new values.
    spec_patch: dict[str, str | float | int | bool] | None = None
    # Set on the final event: a plain-language follow-up the chat posts for the user.
    note: str | None = None


class PartSummary(BaseModel):
    id: str
    name: str
    size_label: str
    status: ValidationStatus
    created_at: datetime
    run_id: str | None = None


class User(BaseModel):
    id: str
    name: str
