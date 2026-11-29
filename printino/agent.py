from pathlib import Path

from dotenv import load_dotenv
from langgraph.graph import END, START, StateGraph

from printino.nodes.cad_generator import cad_generator_node
from printino.nodes.repair import repair_node
from printino.nodes.stl_exporter import stl_exporter_node
from printino.nodes.validator import validator_node
from printino.state import CADState, ValidationStatus

# Load .env once for the whole process
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

MAX_REPAIRS = 3
OK_STATUSES = (ValidationStatus.PRINTABLE, ValidationStatus.REVIEW_REQUIRED)


def check_export(state):
    if state.get("validation_status") == ValidationStatus.GENERATED:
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


def build_graph(checkpointer=None):
    g = StateGraph(CADState)

    g.add_node("cad_generator", cad_generator_node)
    g.add_node("stl_export", stl_exporter_node)
    g.add_node("validator", validator_node)
    g.add_node("repair", repair_node)

    g.add_edge(START, "cad_generator")
    g.add_edge("cad_generator", "stl_export")

    g.add_conditional_edges(
        "stl_export", check_export, {"validate": "validator", "repair": "repair", "finish": END}
    )

    g.add_conditional_edges("validator", check_validation, {"repair": "repair", "finish": END})

    g.add_edge("repair", "stl_export")  # repair already produced code,so it goes straight to export

    return g.compile(checkpointer=checkpointer)


graph = build_graph()
