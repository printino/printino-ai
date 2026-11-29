import logging

from printino.llm import get_chat_model
from printino.nodes.llm_utils import normalize_cad_code
from printino.prompts import build_cad_generator_prompt
from printino.state import ValidationStatus

logger = logging.getLogger(__name__)


def cad_generator_node(state: dict) -> dict:

    logger.info("Generating CAD code")

    llm = get_chat_model()

    prompt = build_cad_generator_prompt(state["cad_spec"])

    response = llm.invoke(prompt)

    # Extract and normalize CAD code
    cad_code = normalize_cad_code(response.text)

    if not cad_code.strip():
        # Do not raise: that would crash the whole graph run.
        # The STL step sees cad_code=None and routes the error to repair.
        error = "The model returned empty CAD code."
        logger.warning("%s Repair will handle it.", error)

        return {
            **state,
            "cad_code": None,
            "validation_status": ValidationStatus.FAILED,
            "validation_results": {},
            "stl_path": None,
            "error_message": error,
        }

    logger.debug("Generated CAD code:\n%s", cad_code)

    return {
        **state,
        "cad_code": cad_code,
        "error_message": None,
    }
