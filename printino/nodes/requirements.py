# nodes/requirements.py

import os
from dotenv import load_dotenv
import time

from langchain_google_genai import ChatGoogleGenerativeAI

from state import CADRequirements

load_dotenv()


# ==========================================
# LLM CONFIGURATION
# ==========================================

llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0
)


# ==========================================
# STRUCTURED OUTPUT
# ==========================================

structured_llm = llm.with_structured_output(
    CADRequirements,
    method="json_schema"
)


prompt = f"""
You are an expert mechanical engineering CAD requirements analyst.

Your task is to understand a user's natural language description
and extract all requirements needed to create a 3D CAD model.

Extract:

1. Object type
2. Object description
3. Overall dimensions X, Y, Z
4. Units
5. Wall thickness
6. Hole diameters
7. Number of holes
8. Hole positions
9. Dimensional tolerance
10. Additional geometric parameters

IMPORTANT RULES:

- Default units are millimeters.
- Only extract dimensions explicitly provided by the user.
- Never invent missing dimensions.
- Use null for unknown numerical values.
- Identify missing critical information.
- Add clarification questions when necessary.
- Record assumptions explicitly.
- Do not confuse hole diameter with hole radius.
- Do not confuse overall dimensions with internal dimensions.

MODELING READINESS:

Set is_ready_for_modeling to true only when enough
information is available to create the requested geometry.

For simple objects, use reasonable geometric requirements.
For complex objects, ask for missing critical information.

Return data matching the supplied Pydantic schema.
Do not return additional text outside the structured output.
"""


# ==========================================
# REQUIREMENTS NODE
# ==========================================

def requirements_node(state):

    user_prompt = state["user_prompt"]

    messages = [
        {
            "role": "system",
            "content": prompt
        },
        {
            "role": "user",
            "content": user_prompt
        }
    ]

    # Poskusi največ 3-krat, če je Gemini začasno nedosegljiv.
    max_attempts = 3

    for attempt in range(1, max_attempts + 1):
        try:
            requirements = structured_llm.invoke(messages)
            break

        except Exception as e:
            error_text = str(e)

            # Ponovi samo pri začasni napaki strežnika.
            is_temporary_error = (
                "503" in error_text
                or "UNAVAILABLE" in error_text
            )

            if not is_temporary_error or attempt == max_attempts:
                raise

            wait_seconds = 2 ** attempt

            print(
                f"Gemini trenutno ni na voljo. "
                f"Ponovni poskus {attempt}/{max_attempts} "
                f"čez {wait_seconds} sekund..."
            )

            time.sleep(wait_seconds)

    requirements_dict = requirements.model_dump()

    missing = []

    if not requirements.is_ready_for_modeling:

        missing.extend(
            requirements.missing_information
        )

        missing.extend(
            requirements.clarification_questions
        )

        if not missing:
            missing.append(
                "Additional CAD requirements are needed."
            )

    print("\n========== REQUIREMENTS ANALYSIS ==========")

    print(requirements.model_dump_json(indent=2))

    print("===========================================\n")

    return {
        **state,
        "requirements": requirements_dict,
        "missing_requirements": missing
    }