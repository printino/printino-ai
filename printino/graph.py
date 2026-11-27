from langgraph.graph import StateGraph, START, END

from state import CADState
from nodes.requirements import requirements_node
from nodes.cad_generator import cad_generator_node
from nodes.stl_exporter import stl_exporter_node
from nodes.validator import validator_node
from nodes.repair import repair_node


MAX_REPAIRS = 3 # For fast results
OK_STATUSES = ("PRINTABLE", "REVIEW_REQUIRED")


def check_requirements(state):
    if state.get("missing_requirements"):
        return "ask_user"
    return "generate"


def check_export(state):
    # stl_exporter_node sets "generated" on success and "failed" on error.
    if state.get("validation_status") == "generated":
        return "validate"

    if state.get("repair_attempts", 0) < MAX_REPAIRS:
        return "repair"

    return "finish"


def check_validation(state):
    if state.get("validation_status") in OK_STATUSES:
        return "finish"

    if state.get("repair_attempts", 0) < MAX_REPAIRS:
        return "repair"

    return "finish"


builder = StateGraph(CADState)

builder.add_node("requirements", requirements_node)
builder.add_node("cad_generator", cad_generator_node)
builder.add_node("stl_export", stl_exporter_node)
builder.add_node("validator", validator_node)
builder.add_node("repair", repair_node)

builder.add_edge(START, "requirements")

builder.add_conditional_edges(
    "requirements",
    check_requirements,
    {
        "ask_user": END,
        "generate": "cad_generator"
    }
)

builder.add_edge("cad_generator", "stl_export")

builder.add_conditional_edges(
    "stl_export",
    check_export,
    {
        "validate": "validator",
        "repair": "repair",
        "finish": END
    }
)

builder.add_conditional_edges(
    "validator",
    check_validation,
    {
        "repair": "repair",
        "finish": END
    }
)

# Repair already produced new code, so it goes straight to export.
builder.add_edge("repair", "stl_export")

graph = builder.compile()