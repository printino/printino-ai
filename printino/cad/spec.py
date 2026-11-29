from pydantic import BaseModel, ConfigDict, Field


class Dimensions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    x: float | None = Field(default=None, gt=0, description="Overall X dimension in mm")

    y: float | None = Field(default=None, gt=0, description="Overall Y dimension in mm")

    z: float | None = Field(default=None, gt=0, description="Overall Z dimension in mm")


class HoleSpecification(BaseModel):
    model_config = ConfigDict(extra="forbid")

    diameter: float | None = Field(default=None, gt=0, description="Hole diameter in mm")

    count: int | None = Field(default=None, ge=1)

    positions: list[dict[str, float]] = Field(default_factory=list)


class CadSpec(BaseModel):
    """Handoff contract from the chat part to the CAD part.

    The chat part builds this object while talking to the user and passes it to
    the CAD graph once the requirements are complete. All lengths are in millimetres.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    object_type: str = Field(description="Type of object, e.g. 'washer'")

    description: str = Field(description="Free-text description of the object")

    dimensions: Dimensions = Field(default_factory=Dimensions)

    wall_thickness: float | None = Field(default=None, gt=0)

    holes: list[HoleSpecification] = Field(default_factory=list)

    tolerance: float | None = Field(
        default=None, gt=0, description="Allowed deviation from the requested dimensions"
    )

    additional_parameters: dict[str, str | float | int | bool] = Field(default_factory=dict)

    assumptions: list[str] = Field(default_factory=list)
