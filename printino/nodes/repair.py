import json
import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from nodes.cad_generator import invoke_with_retry
from nodes.llm_utils import extract_text, normalize_cad_code
from prompts import REPAIR_RULES

load_dotenv()


def repair_node(state: dict) -> dict:
    print("\nRepairing CAD code...\n")

    api_key = os.getenv("GOOGLE_API_KEY")
    model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

    if not api_key:
        raise ValueError("GOOGLE_API_KEY is missing from .env file.")

    llm = ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=api_key,
        temperature=0,
    )

    requirements = state.get("requirements") or {}
    previous_code = state.get("cad_code") or ""
    error_message = state.get("error_message") or "Unknown CAD generation error."

    # Measured values from the validator (dimensions, watertight, ...).
    validation_results = state.get("validation_results") or {}

    # The errors are already in error_message, so do not send them twice.
    report = {k: v for k, v in validation_results.items() if k != "errors"}

    prompt = f"""
You are an expert Python CadQuery engineer.

The previous CAD code failed. Repair it.

REQUIREMENTS:
{json.dumps(requirements, indent=2, default=str)}

PREVIOUS CAD CODE:
{previous_code}

ERROR:
{error_message}

VALIDATION RESULTS (measured from the exported STL, may be empty):
{json.dumps(report, indent=2, default=str)}

STRICT RULES:
{REPAIR_RULES}
"""

    response = invoke_with_retry(llm, prompt)

    repaired_code = extract_text(response)
    repaired_code = normalize_cad_code(repaired_code)

    if not repaired_code.strip():
        raise ValueError("Gemini returned empty repaired CAD code.")

    if "result" not in repaired_code:
        raise ValueError("Repaired CAD code does not define the required result object.")

    attempts = state.get("repair_attempts", 0) + 1

    print("Repaired CAD code:\n")
    print(repaired_code)

    return {
        **state,
        "cad_code": repaired_code,
        "repair_attempts": attempts,
        "error_message": None,
    }
