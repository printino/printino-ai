import os
import subprocess
import sys
import tempfile
from pathlib import Path

from nodes.code_safety import check_code, format_errors


def _failed(state: dict, error: str) -> dict:
    print("\nSTL export failed:")
    print(error)

    return {
        **state,
        "validation_status": "failed",
        "validation_results": {},
        "stl_path": None,
        "error_message": error,
    }


def _safe_env() -> dict:
    """Minimal environment for the child process.

    Never pass os.environ through: it contains GOOGLE_API_KEY. If CadQuery fails
    to start on your platform, add only the specific variables it needs.
    """
    env: dict = {}

    if sys.platform == "win32":
        env["SYSTEMROOT"] = os.environ.get("SYSTEMROOT", "")

    return env


def stl_exporter_node(state: dict) -> dict:
    cad_code = state.get("cad_code")

    if not cad_code:
        # Keep the error from the previous node (e.g. empty Gemini response).
        return _failed(
            state,
            state.get("error_message") or "No CAD code available for STL export.",
        )

    # Reject unsafe code BEFORE it is executed or any file is touched.
    safety_errors = check_code(cad_code)

    if safety_errors:
        return _failed(state, format_errors(safety_errors))

    project_dir = Path(__file__).resolve().parent.parent
    output_dir = project_dir / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    stl_path = output_dir / "model.stl"

    # Delete the old STL so a silent failure cannot reuse it.
    stl_path.unlink(missing_ok=True)

    # CadQuery je uvožen tudi v ovojni skripti.
    # CAD-koda mora ustvariti objekt result.
    script = f"""
import cadquery as cq

{cad_code}

if "result" not in locals():
    raise RuntimeError(
        "CAD code did not create the required variable named result."
    )

cq.exporters.export(result, {str(stl_path)!r})
"""

    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            script_path = Path(temp_dir) / "generate_model.py"
            script_path.write_text(script, encoding="utf-8")

            process = subprocess.run(
                [sys.executable, "-I", str(script_path)],
                cwd=temp_dir,
                env=_safe_env(),
                capture_output=True,
                text=True,
                timeout=60,
            )

        if process.returncode != 0:
            return _failed(
                state,
                process.stderr or process.stdout or "Unknown STL export error.",
            )

        if not stl_path.is_file() or stl_path.stat().st_size == 0:
            return _failed(state, "STL export did not create a valid, non-empty file.")

        print(f"\nSTL successfully exported: {stl_path}")

        return {
            **state,
            "validation_status": "generated",
            "stl_path": str(stl_path),
            "error_message": None,
        }

    except subprocess.TimeoutExpired:
        return _failed(state, "CAD generation process exceeded the 60-second timeout.")

    except Exception as exc:
        return _failed(state, f"Unexpected STL export error: {exc}")
