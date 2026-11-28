import os
import time

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from prompts import REQUIREMENTS_PROMPT
from state import CADRequirements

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

    # Poskusi največ 3-krat, če je Gemini začasno nedosegljiv.
    max_attempts = 3

    for attempt in range(1, max_attempts + 1):
        try:
            requirements = structured_llm.invoke(messages)
            break

        except Exception as e:
            error_text = str(e)

            # Ponovi samo pri začasni napaki strežnika.
            is_temporary_error = "503" in error_text or "UNAVAILABLE" in error_text

            if not is_temporary_error or attempt == max_attempts:
                raise

            wait_seconds = 2**attempt

            print(
                f"Gemini trenutno ni na voljo. "
                f"Ponovni poskus {attempt}/{max_attempts} "
                f"čez {wait_seconds} sekund..."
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
