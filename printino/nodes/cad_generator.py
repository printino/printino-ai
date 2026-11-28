import os
import random
import re
import time

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from nodes.llm_utils import extract_text, normalize_cad_code
from prompts import CAD_GENERATOR_RULES

load_dotenv()


# Retry configuration
MAX_RETRIES = 5
INITIAL_RETRY_DELAY = 2
MAX_RETRY_DELAY = 30

# HTTP status codes that usually mean "try again later".
TRANSIENT_HTTP_CODES = {429, 500, 502, 503, 504}

# Status names used by the Google API. "UNAVAILABLE" also covers
TRANSIENT_STATUSES = (
    "UNAVAILABLE",
    "RESOURCE_EXHAUSTED",
    "DEADLINE_EXCEEDED",
    "INTERNAL",
)


def is_transient_error(error: Exception) -> bool:
    """Check whether an error is likely temporary."""

    code = getattr(error, "code", None) or getattr(error, "status_code", None)

    if code in TRANSIENT_HTTP_CODES:
        return True

    error_text = str(error).upper()

    if any(status in error_text for status in TRANSIENT_STATUSES):
        return True

    return any(re.search(rf"\b{code}\b", error_text) for code in TRANSIENT_HTTP_CODES)


def invoke_with_retry(llm, prompt: str):
    """Invoke Gemini with retry and exponential backoff."""

    for attempt in range(MAX_RETRIES):
        try:
            return llm.invoke(prompt)

        except Exception as error:
            if not is_transient_error(error):
                raise

            if attempt == MAX_RETRIES - 1:
                print(f"\nGemini API failed after {MAX_RETRIES} attempts.")
                raise

            delay = min(
                INITIAL_RETRY_DELAY * (2**attempt),
                MAX_RETRY_DELAY,
            )

            # Add random jitter to avoid synchronized retries
            delay += random.uniform(0, 1)

            print(f"\nTemporary Gemini API error: {error}")

            print(f"Retrying in {delay:.1f} seconds (attempt {attempt + 2}/{MAX_RETRIES})...")

            time.sleep(delay)


def cad_generator_node(state: dict) -> dict:

    print("\nGenerating CAD code...\n")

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
    user_prompt = state.get("user_prompt", "")

    prompt = f"""
You are an expert Python CAD engineer.

Generate a complete 3D model using CadQuery.

USER REQUEST:
{user_prompt}

STRUCTURED REQUIREMENTS:
{requirements}

STRICT RULES:
{CAD_GENERATOR_RULES}
"""

    # Call Gemini with retry handling
    response = invoke_with_retry(llm, prompt)

    # Extract and normalize CAD code
    cad_code = extract_text(response)
    cad_code = normalize_cad_code(cad_code)

    if not cad_code.strip():
        # Do not raise: that would crash the whole graph run.
        # The STL step sees cad_code=None and routes the error to repair.
        error = "Gemini returned empty CAD code."
        print(f"{error} (repair will handle it)")

        return {
            **state,
            "cad_code": None,
            "validation_status": "failed",
            "validation_results": {},
            "stl_path": None,
            "error_message": error,
        }

    print("Generated CAD code:\n")
    print(cad_code)

    return {
        **state,
        "cad_code": cad_code,
        "error_message": None,
    }
