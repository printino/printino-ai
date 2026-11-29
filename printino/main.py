import logging

from printino.agent import build_graph
from printino.cad.spec import CadSpec, Dimensions, HoleSpecification
from printino.logging_config import setup_logging

logger = logging.getLogger("printino.main")

# Example of the object the chat part hands over.
EXAMPLE_SPEC = CadSpec(
    object_type="spacer",
    description="Cylindrical spacer with a central through hole.",
    dimensions=Dimensions(x=18, y=18, z=12),
    holes=[HoleSpecification(diameter=8.2, count=1)],
)

if __name__ == "__main__":
    setup_logging()
    app = build_graph()
    result = app.invoke({"cad_spec": EXAMPLE_SPEC})
    logger.info("Status: %s", result.get("validation_status"))
    logger.info("STL: %s", result.get("stl_path"))
