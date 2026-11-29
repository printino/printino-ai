"""Archived: requirements extraction from a free-text prompt.

Turning the user's free text into structured requirements is the chat/frontend
part's job, so the CAD graph no longer does it. The graph now receives a finished
`printino.cad.spec.CadSpec` instead.

This code was removed from the graph and is kept here for reference only.
Nothing imports it.
"""

import os
import time
from typing import Literal

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, ConfigDict, Field

from printino.cad.spec import Dimensions, HoleSpecification

# ==========================================
# PROMPT
# ==========================================

REQUIREMENTS_PROMPT = """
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
# EXTRACTION MODEL
# ==========================================


class CADRequirements(BaseModel):
    model_config = ConfigDict(extra="forbid")

    object_type: str = Field(description="Type of requested 3D object")

    description: str = Field(description="Description of the object")

    units: Literal["mm", "cm", "m", "inch"] = "mm"

    dimensions: Dimensions = Field(default_factory=Dimensions)

    wall_thickness: float | None = Field(default=None, gt=0)

    holes: list[HoleSpecification] = Field(default_factory=list)

    tolerance_mm: float | None = Field(default=None, gt=0)

    additional_parameters: dict[str, str | float | int | bool] = Field(default_factory=dict)

    assumptions: list[str] = Field(default_factory=list)

    missing_information: list[str] = Field(default_factory=list)

    clarification_questions: list[str] = Field(default_factory=list)

    is_ready_for_modeling: bool = Field(
        description="Whether enough information exists to generate the model"
    )


# ==========================================
# NODE
# ==========================================

load_dotenv()

# LLM CONFIGURATION
llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0,
)

# STRUCTURED OUTPUT
structured_llm = llm.with_structured_output(CADRequirements, method="json_schema")


def requirements_node(state):

    user_prompt = state["user_prompt"]

    messages = [
        {"role": "system", "content": REQUIREMENTS_PROMPT},
        {"role": "user", "content": user_prompt},
    ]

    # Try up to 3 times if Gemini is temporarily unavailable.
    max_attempts = 3

    for attempt in range(1, max_attempts + 1):
        try:
            requirements = structured_llm.invoke(messages)
            break

        except Exception as e:
            error_text = str(e)

            # Retry only on a temporary server error.
            is_temporary_error = "503" in error_text or "UNAVAILABLE" in error_text

            if not is_temporary_error or attempt == max_attempts:
                raise

            wait_seconds = 2**attempt

            print(
                f"Gemini is currently unavailable. "
                f"Retry {attempt}/{max_attempts} "
                f"in {wait_seconds} seconds..."
            )

            time.sleep(wait_seconds)

    requirements_dict = requirements.model_dump()

    missing = []

    if not requirements.is_ready_for_modeling:
        missing.extend(requirements.missing_information)

        missing.extend(requirements.clarification_questions)

        if not missing:
            missing.append("Additional CAD requirements are needed.")

    print("\n========== REQUIREMENTS ANALYSIS ==========")

    print(requirements.model_dump_json(indent=2))

    print("===========================================\n")

    return {**state, "requirements": requirements_dict, "missing_requirements": missing}


# ==========================================
# GRAPH ROUTING
# ==========================================


def check_requirements(state):
    """Routed START -> requirements -> END ("ask_user") or -> cad_generator ("generate")."""

    if state.get("missing_requirements"):
        return "ask_user"
    return "generate"
