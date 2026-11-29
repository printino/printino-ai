"""Scripted stand-in for the chat agent. No LLM calls.

Picks a canned part from keywords in the conversation. When the user has not given any
size yet, it asks one follow-up question first; after that it returns a draft CadSpec.
"""

import re

from printino.cad.spec import CadSpec, Dimensions, HoleSpecification

from .schemas import ChatMessage, ChatTurnResponse

TEMPLATES: dict[str, CadSpec] = {
    "spacer": CadSpec(
        object_type="spacer",
        description="Round spacer for a shelf with a hole for an M8 bolt.",
        dimensions=Dimensions(x=18, y=18, z=12),
        holes=[HoleSpecification(diameter=8.2, count=1)],
        tolerance=0.2,
        assumptions=[
            "The hole is centred and goes all the way through.",
            "An M8 bolt is 8 mm, so the hole is 8.2 mm to slide on easily.",
        ],
    ),
    "washer": CadSpec(
        object_type="washer",
        description="Flat washer for an M8 bolt.",
        dimensions=Dimensions(x=20, y=20, z=2),
        holes=[HoleSpecification(diameter=8.5, count=1)],
        assumptions=["The washer is flat with no chamfer."],
    ),
    "cable clip": CadSpec(
        object_type="cable clip",
        description="Screw-on clip that holds a 6 mm cable against a wall.",
        holes=[HoleSpecification(diameter=4, count=1)],
        additional_parameters={
            "cable_diameter": 6,
            "base_width": 20,
            "base_length": 25,
            "base_thickness": 3,
        },
        assumptions=["Mounted with one 4 mm screw."],
    ),
    "storage box": CadSpec(
        object_type="storage box",
        description="Small rectangular box with a push-on lid.",
        dimensions=Dimensions(x=80, y=60, z=40),
        wall_thickness=2,
        assumptions=["The lid is a separate part that pushes on."],
    ),
}

KEYWORDS: dict[str, tuple[str, ...]] = {
    "spacer": ("spacer", "standoff", "bush"),
    "washer": ("washer",),
    "cable clip": ("cable", "clip", "wire"),
    "storage box": ("box", "container", "storage"),
}

HAS_NUMBER = re.compile(r"\d")


def _pick_template(text: str) -> str | None:
    lowered = text.lower()
    for name, words in KEYWORDS.items():
        if any(word in lowered for word in words):
            return name
    return None


def reply(messages: list[ChatMessage]) -> ChatTurnResponse:
    user_text = " ".join(m.content for m in messages if m.role == "user")
    template = _pick_template(user_text)

    if template is None:
        return ChatTurnResponse(
            reply=(
                "What kind of part do you need? For example a spacer, a washer, "
                "a cable clip or a small box. Tell me what it's for and I'll ask the rest."
            )
        )

    if not HAS_NUMBER.search(user_text):
        return ChatTurnResponse(
            reply=(
                f"A {template}, got it. Roughly how big should it be? "
                "A rough size in millimetres is fine, or what it has to fit on."
            )
        )

    spec = TEMPLATES[template]
    return ChatTurnResponse(
        reply="Here's what I'll make. Check it before I start:",
        draft_spec=spec,
    )


def fixture_name(spec: CadSpec) -> str:
    """Name of the bundled sample STL that stands in for this spec's generated model."""
    return spec.object_type if spec.object_type in TEMPLATES else "spacer"
