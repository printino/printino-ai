import logging

from printino.llm import get_chat_model
from printino.nodes.llm_utils import normalize_cad_code
from printino.prompts import build_repair_prompt

logger = logging.getLogger(__name__)


def repair_node(state: dict) -> dict:
    logger.info("Repairing CAD code (attempt %d)", state.get("repair_attempts", 0) + 1)

    llm = get_chat_model()

    prompt = build_repair_prompt(
        spec=state["cad_spec"],
        previous_code=state.get("cad_code") or "",
        error_message=state.get("error_message") or "Unknown CAD generation error.",
        # Measured values from the validator (dimensions, watertight, ...).
        validation_results=state.get("validation_results") or {},
    )

    response = llm.invoke(prompt)

    repaired_code = normalize_cad_code(response.text)

    if not repaired_code.strip():
        raise ValueError("The model returned empty repaired CAD code.")

    if "result" not in repaired_code:
        raise ValueError("Repaired CAD code does not define the required result object.")

    attempts = state.get("repair_attempts", 0) + 1

    logger.debug("Repaired CAD code:\n%s", repaired_code)

    return {
        **state,
        "cad_code": repaired_code,
        "repair_attempts": attempts,
        "error_message": None,
    }
