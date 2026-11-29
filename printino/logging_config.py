import logging
import os


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.WARNING,
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
    )
    logging.getLogger("printino").setLevel(os.getenv("LOG_LEVEL", "INFO").upper())
