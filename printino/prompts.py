import json

from printino.cad.spec import CadSpec

REPAIR_RULES = """
1. Return complete, corrected Python code.
2. Use CadQuery.
3. Import CadQuery exactly as: import cadquery as cq
4. The final 3D object MUST be stored in a variable named result.
5. Do not use show_object().
6. Do not export STL files.
7. Do not use print().
8. Do not use external files or network access.
9. Do not use subprocess, os, sys, socket, eval or exec.
10. Preserve the requested dimensions and design.
11. Keep comments on a single physical line.
12. Return only executable Python code.
13. Do not include Markdown fences or explanations.

Make sure the code is syntactically valid and defines result.
"""

CAD_GENERATOR_RULES = """
1. Use Python and CadQuery only.
2. Import CadQuery exactly as: import cadquery as cq
3. The final 3D object MUST be stored in a variable named result.
4. Example: result = cq.Workplane("XY").box(100, 50, 30)
5. Do not use the variable name block or any other name instead of result,
   unless you also assign result = that_variable.
6. Do not export STL files. The application handles STL export.
7. Do not use show_object().
8. Do not use print().
9. Do not use external files or network access.
10. Do not use subprocess, os, sys, socket, eval or exec.
11. Use millimeters as the unit.
12. Keep comments on a single physical line.
13. Return only executable Python code.
14. Do not include Markdown code fences or explanations.

The generated code must define a valid CadQuery object named result.

CAD GENERATION RULES:

1. Generate valid CadQuery Python code only.
2. Use only existing and supported CadQuery methods.
3. Do not use nonexistent methods such as .cone().
4. Every body part must physically intersect with the main body
   or another connected part, unless the object intentionally
   consists of separate components.
5. Avoid unintended floating or disconnected geometry.
6. The final model must be one watertight solid whenever possible.
7. All geometry must respect the specified dimensions.
8. Use unions to connect overlapping geometry where appropriate.
9. Do not create unintended decorative disconnected geometry.
10. Make sure the final result is a valid 3D solid before STL export.

IMPORTANT:
The final model must be suitable for 3D printing.
Prioritize geometric validity over visual complexity.
"""


def build_cad_generator_prompt(spec: CadSpec) -> str:
    """Prompt for the first attempt at generating CadQuery code for `spec`."""

    return f"""
You are an expert Python CAD engineer.

Generate a complete 3D model using CadQuery.

CAD SPECIFICATION (all lengths in millimeters):
{spec.model_dump_json(indent=2)}

STRICT RULES:
{CAD_GENERATOR_RULES}
"""


def build_repair_prompt(
    spec: CadSpec, previous_code: str, error_message: str, validation_results: dict
) -> str:
    """Prompt for fixing `previous_code` after it failed export or validation."""

    # The errors are already in error_message, so do not send them twice.
    report = {k: v for k, v in validation_results.items() if k != "errors"}

    return f"""
You are an expert Python CadQuery engineer.

The previous CAD code failed. Repair it.

CAD SPECIFICATION (all lengths in millimeters):
{spec.model_dump_json(indent=2)}

PREVIOUS CAD CODE:
{previous_code}

ERROR:
{error_message}

VALIDATION RESULTS (measured from the exported STL, may be empty):
{json.dumps(report, indent=2, default=str)}

STRICT RULES:
{REPAIR_RULES}
"""
