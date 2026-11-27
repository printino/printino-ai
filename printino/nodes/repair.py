import os
import json

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from nodes.llm_utils import extract_text, normalize_cad_code
from nodes.cad_generator import invoke_with_retry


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
{json.dumps(validation_results, indent=2, default=str)}

STRICT RULES:
1. Return complete, corrected Python code.
2. Use CadQuery.
3. Import CadQuery exactly as: import cadquery as cq
4. The final 3D object MUST be stored in a variable named result.
5. Do not use show_object().
6. Do not export STL files.
7. Do not use print().
8. Do not use external files or network access.
9. Do not use subprocess, os, sys, socket, eval or exec.
10. Preserve the requested dimensions and design.
11. Keep comments on a single physical line.
12. Return only executable Python code.
13. Do not include Markdown fences or explanations.

Make sure the code is syntactically valid and defines result.
"""

    response = invoke_with_retry(llm, prompt)

    repaired_code = extract_text(response)
    repaired_code = normalize_cad_code(repaired_code)

    if not repaired_code.strip():
        raise ValueError("Gemini returned empty repaired CAD code.")

    if "result" not in repaired_code:
        raise ValueError(
            "Repaired CAD code does not define the required result object."
        )

    attempts = state.get("repair_attempts", 0) + 1

    print("Repaired CAD code:\n")
    print(repaired_code)

    return {
        **state,
        "cad_code": repaired_code,
        "repair_attempts": attempts,
        "error_message": None,
    }