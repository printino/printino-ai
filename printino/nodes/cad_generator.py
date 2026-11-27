
import os
import time
import random

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from nodes.llm_utils import extract_text, normalize_cad_code


load_dotenv()


# Retry configuration
MAX_RETRIES = 5
INITIAL_RETRY_DELAY = 2
MAX_RETRY_DELAY = 30

TRANSIENT_ERROR_CODES = [
    "429",
    "500",
    "502",
    "503",
    "504",
    "UNAVAILABLE",
    "RESOURCE_EXHAUSTED",
    "INTERNAL",
    "DEADLINE_EXCEEDED",
    "SERVICE UNAVAILABLE",
    "TOO MANY REQUESTS",
]


def is_transient_error(error: Exception) -> bool:
    """Check whether an error is likely temporary."""

    error_text = str(error).upper()

    return any(code in error_text for code in TRANSIENT_ERROR_CODES)


def invoke_with_retry(llm, prompt: str):
    """Invoke Gemini with retry and exponential backoff."""

    for attempt in range(MAX_RETRIES):
        try:
            return llm.invoke(prompt)

        except Exception as error:

            if not is_transient_error(error):
                raise

            if attempt == MAX_RETRIES - 1:
                print(
                    f"\nGemini API failed after "
                    f"{MAX_RETRIES} attempts."
                )
                raise

            delay = min(
                INITIAL_RETRY_DELAY * (2 ** attempt),
                MAX_RETRY_DELAY,
            )

            # Add random jitter to avoid synchronized retries
            delay += random.uniform(0, 1)

            print(
                f"\nTemporary Gemini API error: {error}"
            )

            print(
                f"Retrying in {delay:.1f} seconds "
                f"(attempt {attempt + 2}/{MAX_RETRIES})..."
            )

            time.sleep(delay)


def cad_generator_node(state: dict) -> dict:

    print("\nGenerating CAD code...\n")

    api_key = os.getenv("GOOGLE_API_KEY")
    model_name = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    )

    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY is missing from .env file."
        )

    llm = ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=api_key,
        temperature=0,
    )

    requirements = state.get("requirements") or {}
    user_prompt = state.get("user_prompt", "")

    prompt = f"""
You are an expert Python CAD engineer.

Generate a complete 3D model using CadQuery.

USER REQUEST:
{user_prompt}

STRUCTURED REQUIREMENTS:
{requirements}

STRICT RULES:
1. Use Python and CadQuery only.
2. Import CadQuery exactly as: import cadquery as cq
3. The final 3D object MUST be stored in a variable named result.
4. Example: result = cq.Workplane("XY").box(100, 50, 30)
5. Do not use the variable name block or any other name instead of result,
   unless you also assign result = that_variable.
6. Do not export STL files. The application handles STL export.
7. Do not use show_object().
8. Do not use print().
9. Do not use external files or network access.
10. Do not use subprocess, os, sys, socket, eval or exec.
11. Use millimeters as the unit.
12. Keep comments on a single physical line.
13. Return only executable Python code.
14. Do not include Markdown code fences or explanations.

The generated code must define a valid CadQuery object named result.

CAD GENERATION RULES:

1. Generate valid CadQuery Python code only.
2. Use only existing and supported CadQuery methods.
3. Do not use nonexistent methods such as .cone().
4. Every body part must physically intersect with the main body
   or another connected part, unless the object intentionally
   consists of separate components.
5. Avoid unintended floating or disconnected geometry.
6. The final model must be one watertight solid whenever possible.
7. All geometry must respect the specified dimensions.
8. Use unions to connect overlapping geometry where appropriate.
9. Do not create unintended decorative disconnected geometry.
10. Make sure the final result is a valid 3D solid before STL export.

IMPORTANT:
The final model must be suitable for 3D printing.
Prioritize geometric validity over visual complexity.

"""

    # Call Gemini with retry handling
    response = invoke_with_retry(llm, prompt)

    # Extract and normalize CAD code
    cad_code = extract_text(response)
    cad_code = normalize_cad_code(cad_code)

    if not cad_code.strip():
        raise ValueError(
            "Gemini returned empty CAD code."
        )

    if "result" not in cad_code:
        raise ValueError(
            "Generated CAD code does not define "
            "the required result object."
        )

    # Check Python syntax before STL export
    try:
        compile(cad_code, "<generated_cad_code>", "exec")
    except SyntaxError as error:
        print(f"Syntax error in generated code (repair will handle it): {error}")

    print("Generated CAD code:\n")
    print(cad_code)

    return {
        **state,
        "cad_code": cad_code,
        "error_message": None,
    }
