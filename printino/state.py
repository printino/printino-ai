from enum import StrEnum
from typing import TypedDict

from printino.cad.spec import CadSpec


class ValidationStatus(StrEnum):
    """Status of a CAD run, stored in CADState["validation_status"]."""

    # Initial value, before any node has run.
    PENDING = "pending"

    # Set by the STL exporter (and by the generator when it returns no code).
    GENERATED = "generated"  # STL exported, ready for validation
    FAILED = "failed"  # no code, or the code did not produce an STL

    # Set by the validator.
    PRINTABLE = "printable"
    REVIEW_REQUIRED = "review_required"  # warnings only
    NOT_PRINTABLE = "not_printable"  # at least one error

    # Set by the test runner when a node raises.
    FAILED_EXCEPTION = "failed_exception"


class CADState(TypedDict):
    cad_spec: CadSpec

    # Folder name under output/ for this run's files; the STL exporter creates one if unset.
    run_id: str | None

    print_settings: dict

    cad_code: str | None

    stl_path: str | None

    validation_results: dict

    validation_status: ValidationStatus

    repair_attempts: int

    error_message: str | None
