import logging
import os
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime
from pathlib import Path

from printino.nodes.code_guard import check_cad_code
from printino.state import ValidationStatus

logger = logging.getLogger(__name__)

# Each run gets its own folder here: output/<run_id>/model.py and model.stl.
OUTPUT_DIR = Path(__file__).resolve().parents[2] / "output"

# The only environment variables the generated code gets: no API keys or AWS credentials.
CHILD_ENV_VARS = ("PATH", "HOME", "TMPDIR", "LANG", "LC_ALL", "SYSTEMROOT")


def child_env() -> dict[str, str]:
    return {name: os.environ[name] for name in CHILD_ENV_VARS if name in os.environ}


def new_run_id() -> str:
    return f"{datetime.now():%Y%m%d-%H%M%S}-{uuid.uuid4().hex[:6]}"


def build_export_script(cad_code: str, stl_path: Path) -> str:
    # script needed for cad
    return f"""
import cadquery as cq

{cad_code}

if "result" not in locals():
    raise RuntimeError(
        "CAD code did not create the required variable named result."
    )

cq.exporters.export(result, {str(stl_path)!r})
"""


def stl_exporter_node(state: dict) -> dict:
    cad_code = state.get("cad_code")

    if not cad_code:
        return {
            **state,
            "validation_status": ValidationStatus.FAILED,
            "validation_results": {},
            "stl_path": None,
            "error_message": "No CAD code available for STL export.",
        }

    run_id = state.get("run_id") or new_run_id()
    run_dir = OUTPUT_DIR / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    # Every result below carries the run id, so retries reuse the same folder.
    state = {**state, "run_id": run_id}

    # Save the code before exporting, so the code of a failed attempt can be inspected too.
    (run_dir / "model.py").write_text(cad_code, encoding="utf-8")

    stl_path = run_dir / "model.stl"

    # Delete the old STL so a silent failure cannot reuse it.
    stl_path.unlink(missing_ok=True)

    problems = check_cad_code(cad_code)

    if problems:
        error = "CAD code was rejected before running:\n" + "\n".join(problems)
        logger.warning(error)

        return {
            **state,
            "validation_status": ValidationStatus.FAILED,
            "validation_results": {},
            "stl_path": None,
            "error_message": error,
        }

    script = build_export_script(cad_code, stl_path)

    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            script_path = Path(temp_dir) / "generate_model.py"
            script_path.write_text(script, encoding="utf-8")

            process = subprocess.run(
                [sys.executable, str(script_path)],
                capture_output=True,
                text=True,
                timeout=60,
                cwd=temp_dir,
                env=child_env(),
            )

        if process.returncode != 0:
            error = process.stderr or process.stdout or "Unknown STL export error."

            logger.warning("STL export failed:\n%s", error)

            return {
                **state,
                "validation_status": ValidationStatus.FAILED,
                "validation_results": {},
                "stl_path": None,
                "error_message": error,
            }

        if not stl_path.is_file() or stl_path.stat().st_size == 0:
            error = "STL export did not create a valid, non-empty file."

            return {
                **state,
                "validation_status": ValidationStatus.FAILED,
                "validation_results": {},
                "stl_path": None,
                "error_message": error,
            }

        logger.info("STL exported: %s", stl_path)

        return {
            **state,
            "validation_status": ValidationStatus.GENERATED,
            "stl_path": str(stl_path),
            "error_message": None,
        }

    except subprocess.TimeoutExpired:
        error = "CAD generation process exceeded the 60-second timeout."

    except Exception as exc:
        error = f"Unexpected STL export error: {exc}"

    logger.warning("STL export failed: %s", error)

    return {
        **state,
        "validation_status": ValidationStatus.FAILED,
        "validation_results": {},
        "stl_path": None,
        "error_message": error,
    }
