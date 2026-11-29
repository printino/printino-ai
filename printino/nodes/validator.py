import logging
from pathlib import Path

import numpy as np
import trimesh

from printino.state import ValidationStatus

logger = logging.getLogger(__name__)


# PRINTER PROFILE: BAMBU LAB A1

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


def _build_result(state, status, results, errors, warnings):
    """Single place that builds the validator output.

    `errors` is the only source of truth: error_message is derived from it,
    so the two can never disagree.
    """
    results.update(
        valid=len(errors) == 0,
        status=status,
        errors=errors,
        warnings=warnings,
    )

    logger.info("Validation: %s (%d errors, %d warnings)", status, len(errors), len(warnings))

    return {
        **state,
        "validation_status": status,
        "validation_results": results,
        "error_message": "\n".join(errors) if errors else None,
    }


def _status(errors, warnings):
    if errors:
        return ValidationStatus.NOT_PRINTABLE

    if warnings:
        return ValidationStatus.REVIEW_REQUIRED

    return ValidationStatus.PRINTABLE


def _load_mesh(stl_path):
    mesh = trimesh.load_mesh(stl_path, process=True)

    if not isinstance(mesh, trimesh.Trimesh):
        raise TypeError("Loaded object is not a Trimesh mesh.")

    if mesh.is_empty or len(mesh.vertices) == 0 or len(mesh.faces) == 0:
        raise ValueError("Mesh is empty or contains no geometry.")

    return mesh


def _check_mesh(mesh, results):
    """Basic mesh validity: watertight, winding, volume."""

    volume = float(mesh.volume)
    volume_is_finite = bool(np.isfinite(volume))

    results.update(
        vertices=int(len(mesh.vertices)),
        faces=int(len(mesh.faces)),
        watertight=bool(mesh.is_watertight),
        winding_consistent=bool(mesh.is_winding_consistent),
        is_volume=bool(mesh.is_volume),
        bounds=mesh.bounds.tolist(),
        extents=mesh.extents.tolist(),
        volume=volume,
    )

    checks = [
        (bool(np.isfinite(mesh.vertices).all()), "Mesh contains non-finite vertex coordinates."),
        (bool(mesh.is_watertight), "Mesh is not watertight."),
        (bool(mesh.is_winding_consistent), "Mesh has inconsistent face winding."),
        (bool(mesh.is_volume), "Mesh is not a valid volume."),
        (volume_is_finite, "Mesh volume is not finite."),
        (not volume_is_finite or volume > 0, "Mesh volume is zero or negative."),
    ]

    return [message for passed, message in checks if not passed]


def _check_components(mesh, results):
    """Separate bodies are only a warning."""

    try:
        components = mesh.split(only_watertight=False)
    except Exception as split_error:
        return [f"Could not count components: {split_error}"]

    results["components"] = len(components)

    if len(components) > 1:
        return [
            f"Mesh contains {len(components)} separate components. "
            "Check whether all components are intentional."
        ]

    return []


def _check_dimensions(mesh, spec, results):
    """Compare the measured size with the requested size. Both are in mm."""

    expected = [spec.dimensions.x, spec.dimensions.y, spec.dimensions.z]

    if any(value is None for value in expected):
        return []

    expected_mm = np.array(expected, dtype=float)
    actual = np.array(mesh.extents, dtype=float)

    tolerance = spec.tolerance

    if tolerance is None:
        tolerance = max(0.1, float(np.max(expected_mm)) * 0.01)

    errors = []

    for axis, exp, act in zip("xyz", expected_mm, actual, strict=True):
        difference = abs(exp - act)

        if difference > tolerance:
            errors.append(
                f"{axis.upper()} dimension: "
                f"expected {exp:.3f} mm, "
                f"actual {act:.3f} mm, "
                f"difference {difference:.3f} mm."
            )

    results["expected_dimensions"] = expected_mm.tolist()
    results["actual_dimensions"] = actual.tolist()
    results["dimension_tolerance_mm"] = float(tolerance)

    return errors


def _check_printer_fit(mesh, results):
    """Check that the model fits on the Bambu Lab A1 build plate."""

    printer_volume = PRINTER_PROFILE["build_volume"]
    margin = PRINTER_PROFILE["bed_margin"]

    extents = np.array(mesh.extents, dtype=float)

    # Allow 90-degree rotation on the print bed.
    footprint = sorted([extents[0], extents[1]])

    max_x = printer_volume["x"] - margin * 2
    max_y = printer_volume["y"] - margin * 2
    max_z = printer_volume["z"]

    results["printer"] = PRINTER_PROFILE["name"]
    results["printer_limits_mm"] = {"x": max_x, "y": max_y, "z": max_z}
    results["printer_fit"] = {
        "footprint_x": float(footprint[0]),
        "footprint_y": float(footprint[1]),
        "height_z": float(extents[2]),
    }

    errors = []

    if footprint[0] > max_x or footprint[1] > max_y:
        errors.append("Model footprint exceeds Bambu Lab A1 build area.")

    if extents[2] > max_z:
        errors.append("Model height exceeds Bambu Lab A1 build height.")

    return errors


def validator_node(state):
    stl_path = state.get("stl_path")
    spec = state["cad_spec"]

    if not stl_path:
        return _build_result(
            state, ValidationStatus.NOT_PRINTABLE, {}, ["STL path is missing."], []
        )

    if not Path(stl_path).is_file():
        return _build_result(
            state, ValidationStatus.NOT_PRINTABLE, {}, ["STL file does not exist."], []
        )

    results: dict = {}
    errors: list[str] = []
    warnings: list[str] = []

    try:
        mesh = _load_mesh(stl_path)

        errors += _check_mesh(mesh, results)
        warnings += _check_components(mesh, results)

        errors += _check_dimensions(mesh, spec, results)
        errors += _check_printer_fit(mesh, results)

    except Exception as e:
        return _build_result(state, ValidationStatus.NOT_PRINTABLE, results, [str(e)], warnings)

    return _build_result(state, _status(errors, warnings), results, errors, warnings)
