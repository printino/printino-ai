"""Run every CAD test case through the graph and save the results.

Calls the live LLM. Run from the repository root with:

    uv run python tests/run_all_tests_first_stage.py
"""

import json
import logging
import shutil
from pathlib import Path

from cad_specs import TEST_CASES

from printino.agent import OK_STATUSES, build_graph
from printino.cad.spec import CadSpec
from printino.logging_config import setup_logging
from printino.state import ValidationStatus

# Under "printino" so setup_logging() shows it at LOG_LEVEL.
logger = logging.getLogger("printino.tests")

TESTS_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = TESTS_DIR / "output"
TEST_OUTPUT_DIR = OUTPUT_DIR / "test_results"


def create_initial_state(spec: CadSpec) -> dict:
    """Create a fresh state for each individual test."""

    return {
        "cad_spec": spec,
        "run_id": None,
        "print_settings": {
            "printer": "Bambu Lab A1",
            "material": "PLA",
            "nozzle_diameter": 0.4,
        },
        "cad_code": None,
        "stl_path": None,
        "validation_results": {},
        "validation_status": ValidationStatus.PENDING,
        "repair_attempts": 0,
        "error_message": None,
    }


def save_test_results(name: str, state: dict) -> None:
    """Save the spec, CAD code, STL and validation report for an individual test."""

    test_dir = TEST_OUTPUT_DIR / name
    test_dir.mkdir(parents=True, exist_ok=True)

    # Save the spec.
    spec_path = test_dir / "spec.json"
    spec_path.write_text(state["cad_spec"].model_dump_json(indent=4), encoding="utf-8")

    # Save generated CAD code.
    cad_code = state.get("cad_code")

    if cad_code:
        cad_path = test_dir / "model.py"
        cad_path.write_text(cad_code, encoding="utf-8")

    # Copy STL if it exists.
    stl_path = state.get("stl_path")

    if stl_path and Path(stl_path).is_file():
        destination = test_dir / "model.stl"

        shutil.copy2(stl_path, destination)

    # Save validation report.
    report_path = test_dir / "validation.json"

    report_path.write_text(
        json.dumps(
            state.get("validation_results", {}),
            indent=4,
            ensure_ascii=False,
            default=str,
        ),
        encoding="utf-8",
    )


def run_single_test(graph, test: dict) -> dict:
    """Run the CAD graph for one spec."""

    name = test["name"]
    spec = test["spec"]

    logger.info("=== TEST: %s ===", name)
    logger.debug("Spec:\n%s", spec.model_dump_json(indent=2))

    state = create_initial_state(spec)

    try:
        # Stream instead of invoke so the last state is kept if a node raises.
        for update in graph.stream(state, stream_mode="values"):
            state = update

        save_test_results(name, state)

        results = state.get("validation_results", {})

        return {
            "name": name,
            "status": state["validation_status"],
            "repair_attempts": state.get("repair_attempts", 0),
            "stl_path": state.get("stl_path"),
            "errors": results.get("errors", []),
            "warnings": results.get("warnings", []),
            "spec": spec.model_dump(),
        }

    except Exception as exc:
        logger.exception("Test %s failed with an exception", name)

        state["validation_status"] = ValidationStatus.FAILED_EXCEPTION
        state["error_message"] = str(exc)

        save_test_results(name, state)

        return {
            "name": name,
            "status": ValidationStatus.FAILED_EXCEPTION,
            "repair_attempts": state.get("repair_attempts", 0),
            "stl_path": state.get("stl_path"),
            "errors": [str(exc)],
            "warnings": [],
            "spec": spec.model_dump(),
        }


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    TEST_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    graph = build_graph()
    results = []

    logger.info("Starting %d CAD tests", len(TEST_CASES))

    for index, test in enumerate(TEST_CASES, start=1):
        logger.info("Running test %d/%d", index, len(TEST_CASES))

        result = run_single_test(graph, test)
        results.append(result)

    # Save overall summary.
    summary_path = TEST_OUTPUT_DIR / "summary.json"

    summary_path.write_text(
        json.dumps(
            results,
            indent=4,
            ensure_ascii=False,
            default=str,
        ),
        encoding="utf-8",
    )

    # Log final summary.
    logger.info("=== FINAL TEST SUMMARY ===")

    for result in results:
        logger.info(
            "%-30s %-20s repairs: %d", result["name"], result["status"], result["repair_attempts"]
        )

    successful = sum(1 for result in results if result["status"] in OK_STATUSES)

    total = len(results)

    logger.info("Successful tests: %d/%d", successful, total)
    logger.info("Failed tests: %d/%d", total - successful, total)
    logger.info("Summary saved to: %s", summary_path)
    logger.info("Individual results: %s", TEST_OUTPUT_DIR)


if __name__ == "__main__":
    setup_logging()
    main()
