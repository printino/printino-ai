import subprocess
import sys
import tempfile
from pathlib import Path


def stl_exporter_node(state: dict) -> dict:
    cad_code = state.get("cad_code")

    if not cad_code:
        return {
            **state,
            "validation_status": "failed",
            "validation_results": {},
            "stl_path": None,
            "error_message": "No CAD code available for STL export.",
        }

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
                [sys.executable, str(script_path)],
                capture_output=True,
                text=True,
                timeout=60,
                cwd=temp_dir,
            )

        if process.returncode != 0:
            error = process.stderr or process.stdout or "Unknown STL export error."

            print("\nSTL export failed:")
            print(error)

            return {
                **state,
                "validation_status": "failed",
                "validation_results": {},
                "stl_path": None,
                "error_message": error,
            }

        if not stl_path.is_file() or stl_path.stat().st_size == 0:
            error = "STL export did not create a valid, non-empty file."

            return {
                **state,
                "validation_status": "failed",
                "validation_results": {},
                "stl_path": None,
                "error_message": error,
            }

        print(f"\nSTL successfully exported: {stl_path}")

        return {
            **state,
            "validation_status": "generated",
            "stl_path": str(stl_path),
            "error_message": None,
        }

    except subprocess.TimeoutExpired:
        error = "CAD generation process exceeded the 60-second timeout."

    except Exception as exc:
        error = f"Unexpected STL export error: {exc}"

    print("\nSTL export failed:")
    print(error)

    return {
        **state,
        "validation_status": "failed",
        "validation_results": {},
        "stl_path": None,
        "error_message": error,
    }
