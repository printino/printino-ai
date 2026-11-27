from typing import Literal, TypedDict

from pydantic import BaseModel, ConfigDict, Field

# ==========================================
# DIMENSIONS
# ==========================================

class Dimensions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    x: float | None = Field(
        default=None,
        gt=0,
        description="Overall X dimension"
    )

    y: float | None = Field(
        default=None,
        gt=0,
        description="Overall Y dimension"
    )

    z: float | None = Field(
        default=None,
        gt=0,
        description="Overall Z dimension"
    )


# ==========================================
# HOLE SPECIFICATION
# ==========================================

class HoleSpecification(BaseModel):
    model_config = ConfigDict(extra="forbid")

    diameter: float | None = Field(
        default=None,
        gt=0
    )

    count: int | None = Field(
        default=None,
        ge=1
    )

    positions: list[dict[str, float]] = Field(
        default_factory=list
    )


# ==========================================
# CAD REQUIREMENTS
# ==========================================

class CADRequirements(BaseModel):
    model_config = ConfigDict(extra="forbid")

    object_type: str = Field(
        description="Type of requested 3D object"
    )

    description: str = Field(
        description="Description of the object"
    )

    units: Literal["mm", "cm", "m", "inch"] = "mm"

    dimensions: Dimensions = Field(
        default_factory=Dimensions
    )

    wall_thickness: float | None = Field(
        default=None,
        gt=0
    )

    holes: list[HoleSpecification] = Field(
        default_factory=list
    )

    tolerance_mm: float | None = Field(
        default=None,
        gt=0
    )

    additional_parameters: dict[str, str | float | int | bool] = Field(
        default_factory=dict
    )

    assumptions: list[str] = Field(
        default_factory=list
    )

    missing_information: list[str] = Field(
        default_factory=list
    )

    clarification_questions: list[str] = Field(
        default_factory=list
    )

    is_ready_for_modeling: bool = Field(
        description="Whether enough information exists to generate the model"
    )


# ==========================================
# LANGGRAPH STATE
# ==========================================

class CADState(TypedDict):
    user_prompt: str

    requirements: dict | None

    missing_requirements: list[str]

    print_settings: dict

    cad_code: str | None

    stl_path: str | None

    validation_results: dict

    validation_status: str

    repair_attempts: int

    error_message: str | None