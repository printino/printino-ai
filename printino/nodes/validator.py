from pathlib import Path

import numpy as np
import trimesh


# =====================================================
# PRINTER PROFILE: BAMBU LAB A1
# =====================================================

PRINTER_PROFILE = {
    "name": "Bambu Lab A1",

    "build_volume": {
        "x": 256.0,
        "y": 256.0,
        "z": 256.0,
    },

    "bed_margin": 3.0,

    "nozzle_diameter": 0.4,

    "recommended_materials": [
        "PLA",
        "PETG",
        "TPU",
        "PVA",
    ],

    "not_recommended_materials": [
        "ABS",
        "ASA",
        "PC",
        "PA",
    ],
}


# =====================================================
# VALIDATOR NODE
# =====================================================

def validator_node(state: dict) -> dict:

    stl_path = state.get("stl_path")
    requirements = state.get("requirements") or {}
    print_settings = state.get("print_settings") or {}

    errors = []
    warnings = []
    results = {}

    # -------------------------------------------------
    # 1. Check whether STL exists
    # -------------------------------------------------

    if not stl_path:

        return {
            **state,
            "validation_status": "NOT_PRINTABLE",
            "validation_results": {
                "valid": False,
                "errors": ["STL path is missing."],
                "warnings": [],
            },
            "error_message": "STL path is missing.",
        }

    if not Path(stl_path).is_file():

        return {
            **state,
            "validation_status": "NOT_PRINTABLE",
            "validation_results": {
                "valid": False,
                "errors": ["STL file does not exist."],
                "warnings": [],
            },
            "error_message": "STL file does not exist.",
        }

    # -------------------------------------------------
    # 2. Load STL
    # -------------------------------------------------

    try:

        mesh = trimesh.load_mesh(
            stl_path,
            process=True
        )

        if not isinstance(mesh, trimesh.Trimesh):
            raise TypeError("Loaded object is not a Trimesh mesh.")

        if mesh.is_empty:
            errors.append("Mesh is empty.")

        if len(mesh.vertices) == 0:
            errors.append("Mesh has no vertices.")

        if len(mesh.faces) == 0:
            errors.append("Mesh has no faces.")

        if errors:
            raise ValueError("Mesh is empty or contains no geometry.")

        # -------------------------------------------------
        # 3. Basic mesh checks
        # -------------------------------------------------

        results["vertices"] = int(len(mesh.vertices))
        results["faces"] = int(len(mesh.faces))

        results["watertight"] = bool(mesh.is_watertight)
        results["winding_consistent"] = bool(
            mesh.is_winding_consistent
        )

        results["is_volume"] = bool(mesh.is_volume)

        results["bounds"] = mesh.bounds.tolist()
        results["extents"] = mesh.extents.tolist()

        results["volume"] = float(mesh.volume)

        if not np.isfinite(mesh.vertices).all():
            errors.append(
                "Mesh contains non-finite vertex coordinates."
            )

        if not mesh.is_watertight:
            errors.append("Mesh is not watertight.")

        if not mesh.is_winding_consistent:
            errors.append("Mesh has inconsistent face winding.")

        if not mesh.is_volume:
            errors.append("Mesh is not a valid volume.")

        if not np.isfinite(mesh.volume):
            errors.append("Mesh volume is not finite.")

        elif mesh.volume <= 0:
            errors.append("Mesh volume is zero or negative.")

        # -------------------------------------------------
        # 4. Connected components
        # -------------------------------------------------

        try:
            components = mesh.split(only_watertight=False)
            results["components"] = len(components)

            if len(components) > 1:
                warnings.append(
                    f"Mesh contains {len(components)} separate components. "
                    "Check whether all components are intentional."
                )
        except Exception as split_error:
            warnings.append(f"Could not count components: {split_error}")

        # -------------------------------------------------
        # 5. Expected dimensions check
        # -------------------------------------------------

        dimensions = requirements.get("dimensions", {})

        expected = [
            dimensions.get("x"),
            dimensions.get("y"),
            dimensions.get("z"),
        ]

        if all(value is not None for value in expected):

            expected = np.array(expected, dtype=float)
            actual = np.array(mesh.extents, dtype=float)

            tolerance = requirements.get("tolerance_mm")

            if tolerance is None:
                tolerance = max(
                    0.1,
                    float(np.max(expected)) * 0.01
                )

            dimension_errors = []

            for axis, exp, act in zip(
                ["x", "y", "z"],
                expected,
                actual
            ):

                difference = abs(exp - act)

                if difference > tolerance:
                    dimension_errors.append(
                        f"{axis.upper()} dimension: "
                        f"expected {exp} mm, "
                        f"actual {act:.3f} mm, "
                        f"difference {difference:.3f} mm."
                    )

            results["expected_dimensions"] = expected.tolist()
            results["actual_dimensions"] = actual.tolist()

            results["dimension_tolerance_mm"] = float(tolerance)

            if dimension_errors:
                errors.extend(dimension_errors)

        # -------------------------------------------------
        # 6. Bambu Lab A1 build volume check
        # -------------------------------------------------

        printer = PRINTER_PROFILE

        printer_volume = printer["build_volume"]
        margin = printer["bed_margin"]

        actual_extents = np.array(
            mesh.extents,
            dtype=float
        )

        # Allow 90-degree rotation on the print bed.
        footprint = sorted([
            actual_extents[0],
            actual_extents[1]
        ])

        max_x = printer_volume["x"] - margin * 2
        max_y = printer_volume["y"] - margin * 2
        max_z = printer_volume["z"]

        results["printer"] = printer["name"]

        results["printer_limits_mm"] = {
            "x": max_x,
            "y": max_y,
            "z": max_z,
        }

        results["printer_fit"] = {
            "footprint_x": float(footprint[0]),
            "footprint_y": float(footprint[1]),
            "height_z": float(actual_extents[2]),
        }

        if footprint[0] > max_x or footprint[1] > max_y:
            errors.append(
                "Model footprint exceeds Bambu Lab A1 build area."
            )

        if actual_extents[2] > max_z:
            errors.append(
                "Model height exceeds Bambu Lab A1 build height."
            )

        if errors:

            status = "NOT_PRINTABLE"

        elif warnings:

            status = "REVIEW_REQUIRED"

        else:

            status = "PRINTABLE"

        results["valid"] = len(errors) == 0
        results["status"] = status

        results["errors"] = errors
        results["warnings"] = warnings

        return {
            **state,

            "validation_status": status,

            "validation_results": results,

            "error_message": (
                "\n".join(errors)
                if errors
                else None
            ),
        }

    except Exception as e:

        results["valid"] = False
        results["status"] = "NOT_PRINTABLE"

        results["errors"] = [str(e)]
        results["warnings"] = warnings

        return {
            **state,

            "validation_status": "NOT_PRINTABLE",

            "validation_results": results,

            "error_message": str(e),
        }