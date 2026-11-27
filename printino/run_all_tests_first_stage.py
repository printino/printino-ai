
import json
import shutil
import traceback
from pathlib import Path

from tests_prompts import TEST_PROMPTS

from nodes.requirements import requirements_node
from nodes.cad_generator import cad_generator_node
from nodes.stl_exporter import stl_exporter_node
from nodes.validator import validator_node
from nodes.repair import repair_node


PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_DIR / "output"
TEST_OUTPUT_DIR = OUTPUT_DIR / "test_results"

MAX_REPAIR_ATTEMPTS = 3 # Ideja je tu dati veci broj npr. 6


def create_initial_state(prompt: str) -> dict:
    """Create a fresh state for each individual test."""

    return {
        "user_prompt": prompt,

        "requirements": None,
        "missing_requirements": [],

        "print_settings": {
            "printer": "Bambu Lab A1",
            "material": "PLA",
            "nozzle_diameter": 0.4,
        },

        "cad_code": None,
        "stl_path": None,
        "validation_results": {},
        "validation_status": "pending",
        "repair_attempts": 0,
        "error_message": None,
    }


def save_test_results(name: str, state: dict) -> None:
    """Save CAD code, requirements and STL for an individual test."""

    test_dir = TEST_OUTPUT_DIR / name
    test_dir.mkdir(parents=True, exist_ok=True)

    # Save requirements.
    requirements_path = test_dir / "requirements.json"

    requirements_path.write_text(
        json.dumps(
            state.get("requirements"),
            indent=4,
            ensure_ascii=False,
            default=str,
        ),
        encoding="utf-8",
    )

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


def run_single_test(test: dict) -> dict:
    """Run the complete CAD pipeline for one prompt."""

    name = test["name"]
    prompt = test["prompt"]

    print("\n" + "=" * 70)
    print(f"TEST: {name}")
    print("=" * 70)
    print(f"\nPrompt:\n{prompt}\n")

    state = create_initial_state(prompt)

    try:
        # 1. Analyze the prompt.
        print("\n[1/4] Analyzing requirements...\n")

        state = requirements_node(state)

        print("\nExtracted requirements:")
        print(
            json.dumps(
                state.get("requirements"),
                indent=2,
                ensure_ascii=False,
                default=str,
            )
        )

        # 2. Generate CAD code.
        print("\n[2/4] Generating CAD code...\n")

        state = cad_generator_node(state)

        # 3. Export and validate, with repair loop.
        for attempt in range(MAX_REPAIR_ATTEMPTS + 1):
            print(
                f"\n[3/4] Export and validation "
                f"attempt {attempt + 1}/{MAX_REPAIR_ATTEMPTS + 1}\n"
            )

            state = stl_exporter_node(state)

            if state.get("validation_status") == "failed":
                validation_ok = False

            else:
                state = validator_node(state)

                results = state.get("validation_results", {})
                validation_ok = results.get("valid", False)

                # REVIEW_REQUIRED is not a geometry failure.
                if state.get("validation_status") == "REVIEW_REQUIRED":
                    validation_ok = True

                if state.get("validation_status") == "PRINTABLE":
                    validation_ok = True

            if validation_ok:
                print("\nTest passed geometry validation.")
                break

            if attempt >= MAX_REPAIR_ATTEMPTS:
                print("\nMaximum repair attempts reached.")
                break

            # Collect errors for the repair node.
            results = state.get("validation_results", {})

            errors = results.get("errors", [])

            if not errors:
                errors = [
                    state.get("error_message")
                    or "STL export or validation failed."
                ]

            state["error_message"] = "\n".join(
                str(error) for error in errors
            )

            print("\nRepairing model...")
            state = repair_node(state)

        # 4. Save the final results.
        save_test_results(name, state)

        status = state.get("validation_status", "unknown")

        results = state.get("validation_results", {})
        errors = results.get("errors", [])
        warnings = results.get("warnings", [])

        return {
            "name": name,
            "status": status,
            "repair_attempts": state.get("repair_attempts", 0),
            "stl_path": state.get("stl_path"),
            "errors": errors,
            "warnings": warnings,
            "requirements": state.get("requirements"),
        }

    except Exception as exc:
        print(f"\nTEST FAILED WITH EXCEPTION: {exc}")
        traceback.print_exc()

        state["validation_status"] = "FAILED_EXCEPTION"
        state["error_message"] = str(exc)

        save_test_results(name, state)

        return {
            "name": name,
            "status": "FAILED_EXCEPTION",
            "repair_attempts": state.get("repair_attempts", 0),
            "stl_path": state.get("stl_path"),
            "errors": [str(exc)],
            "warnings": [],
            "requirements": state.get("requirements"),
        }


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    TEST_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    results = []

    print("\n")
    print("#" * 70)
    print("STARTING ALL CAD TESTS")
    print("#" * 70)

    for index, test in enumerate(TEST_PROMPTS, start=1):
        print(f"\nRunning test {index}/{len(TEST_PROMPTS)}")

        result = run_single_test(test)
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

    # Print final summary.
    print("\n")
    print("#" * 70)
    print("FINAL TEST SUMMARY")
    print("#" * 70)

    for result in results:
        print(
            f"{result['name']:<30} "
            f"{result['status']:<20} "
            f"repairs: {result['repair_attempts']}"
        )

    successful = sum(
        1
        for result in results
        if result["status"] in ("PRINTABLE", "REVIEW_REQUIRED")
    )

    total = len(results)

    print("\n" + "-" * 70)
    print(f"Successful tests: {successful}/{total}")
    print(f"Failed tests: {total - successful}/{total}")
    print(f"Summary saved to: {summary_path}")
    print(f"Individual results: {TEST_OUTPUT_DIR}")
    print("-" * 70)


if __name__ == "__main__":
    main()
