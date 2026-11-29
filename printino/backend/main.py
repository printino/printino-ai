"""Printino MVP API: mocked chat, runs and parts. No auth, LLM or CAD work.

Run from the repository root:

    uv run fastapi dev printino/backend/main.py
"""

import logging
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, StreamingResponse

from printino.cad.spec import CadSpec

from . import mock_chat, mock_runs
from .schemas import ChatTurnRequest, ChatTurnResponse, PartSummary, RunCreated, User

logger = logging.getLogger("printino.api")

FIXTURES = Path(__file__).resolve().parent / "fixtures"

FAKE_USER = User(id="demo", name="Demo user")

# History is empty in the MVP: the rail shows only the part being made (no un-openable rows).
SEED_PARTS: list[PartSummary] = []

app = FastAPI(title="Printino API")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/me")
def me() -> User:
    return FAKE_USER


@app.get("/api/parts")
def parts() -> list[PartSummary]:
    return SEED_PARTS


@app.post("/api/chat")
def chat(body: ChatTurnRequest) -> ChatTurnResponse:
    return mock_chat.reply(body.messages)


@app.post("/api/runs", status_code=201)
def create_run(
    spec: CadSpec,
    scenario: Annotated[mock_runs.Scenario, Query()] = "repair",
) -> RunCreated:
    run = mock_runs.create_run(spec, scenario)
    logger.info("run %s created (%s, %s)", run.id, spec.object_type, scenario)
    return RunCreated(run_id=run.id)


def _get_run(run_id: str) -> mock_runs.Run:
    run = mock_runs.RUNS.get(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return run


@app.get("/api/runs/{run_id}/events")
async def run_events(run_id: str) -> StreamingResponse:
    run = _get_run(run_id)

    async def stream():
        async for event in mock_runs.events(run):
            yield f"id: {event.seq}\nevent: step\ndata: {event.model_dump_json()}\n\n"
        yield "event: end\ndata: {}\n\n"

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/api/runs/{run_id}/stl")
def run_stl(run_id: str) -> FileResponse:
    run = _get_run(run_id)
    if run.result not in mock_runs.DOWNLOADABLE:
        raise HTTPException(status_code=409, detail="The part has not passed the print checks")
    path = FIXTURES / f"{run.fixture.replace(' ', '_')}.stl"
    return FileResponse(path, media_type="model/stl", filename=path.name)
