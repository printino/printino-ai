import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from printino.backend import main, mock_runs
from printino.cad.spec import CadSpec

client = TestClient(main.app)

SPACER = {
    "object_type": "spacer",
    "description": "Round spacer",
    "dimensions": {"x": 18, "y": 18, "z": 12},
    "holes": [{"diameter": 8.2, "count": 1}],
}


@pytest.fixture(autouse=True)
def no_step_delay(monkeypatch):
    monkeypatch.setattr(mock_runs, "STEP_DELAY_S", 0)


def chat(*texts: str) -> dict:
    messages = [{"role": "user", "content": t} for t in texts]
    res = client.post("/api/chat", json={"messages": messages})
    assert res.status_code == 200
    return res.json()


def stream(run_id: str) -> list[dict]:
    with client.stream("GET", f"/api/runs/{run_id}/events") as res:
        assert res.headers["content-type"].startswith("text/event-stream")
        body = "".join(res.iter_text())
    return [
        json.loads(line.removeprefix("data: "))
        for block in body.split("\n\n")
        if "event: step" in block
        for line in block.splitlines()
        if line.startswith("data: ")
    ]


def test_health():
    assert client.get("/api/health").json() == {"status": "ok"}


def test_chat_asks_for_size_then_returns_valid_cadspec():
    first = chat("I need a spacer for my shelf")
    assert first["draft_spec"] is None

    second = chat("I need a spacer for my shelf", "about 18 mm wide, 12 mm tall")
    spec = CadSpec.model_validate(second["draft_spec"])
    assert spec.object_type == "spacer"
    assert spec.dimensions.z == 12


def test_chat_unknown_part_asks_what_kind():
    assert chat("hello")["draft_spec"] is None


def test_run_rejects_fields_outside_cadspec():
    res = client.post("/api/runs", json={**SPACER, "colour": "red"})
    assert res.status_code == 422


def test_repair_run_streams_full_sequence_and_unlocks_stl():
    run_id = client.post("/api/runs", json=SPACER).json()["run_id"]
    assert client.get(f"/api/runs/{run_id}/stl").status_code == 409

    events = stream(run_id)
    assert [e["seq"] for e in events] == list(range(len(events)))
    repair = next(e for e in events if e["status"] == "repaired")
    assert repair["attempt"] == 1
    assert repair["spec_patch"] == {"wall_thickness": 1.2}
    CadSpec.model_validate({**SPACER, **repair["spec_patch"]})
    assert events[-1]["step"] == "finish"
    assert events[-1]["note"]
    assert events[-1]["result"] == "printable"

    stl = client.get(f"/api/runs/{run_id}/stl")
    assert stl.status_code == 200
    assert len(stl.content) > 84


@pytest.mark.parametrize(
    ("scenario", "result", "downloadable"),
    [
        ("review", "review_required", True),
        ("not_printable", "not_printable", False),
        ("failed", "failed", False),
    ],
)
def test_scenarios_end_in_their_status(scenario, result, downloadable):
    run_id = client.post(f"/api/runs?scenario={scenario}", json=SPACER).json()["run_id"]
    final = stream(run_id)[-1]
    assert final["result"] == result
    code = client.get(f"/api/runs/{run_id}/stl").status_code
    assert (code == 200) is downloadable


def test_unknown_run_is_404():
    assert client.get("/api/runs/nope/events").status_code == 404


def test_cadspec_schema_snapshot_is_current():
    """The frontend mirrors CadSpec from this snapshot; regenerate it when the model changes."""
    path = Path(__file__).with_name("cadspec.schema.json")
    assert json.loads(path.read_text()) == CadSpec.model_json_schema()
