"""Static safety check for LLM-generated CadQuery code.

This is a fast first filter, NOT a sandbox. It uses an allowlist of imports and
rejects dangerous builtins, dunder access and CadQuery's file-system helpers.
Real isolation must come from running the code in a scrubbed subprocess and,
before exposing the agent to other users, in a container without network access.
"""

import ast

ALLOWED_IMPORTS = {"cadquery", "math"}

# CadQuery helpers that read or write arbitrary files.
BANNED_NAMES = {"exporters", "importers"}

BANNED_CALLS = {
    "eval",
    "exec",
    "compile",
    "open",
    "__import__",
    "getattr",
    "setattr",
    "delattr",
    "globals",
    "locals",
    "vars",
    "input",
    "breakpoint",
}


def _has_banned_part(dotted_name: str) -> bool:
    return any(part in BANNED_NAMES for part in dotted_name.split("."))


def check_code(code: str) -> list[str]:
    """Return a list of problems found in `code`. An empty list means OK."""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return [f"SyntaxError: {e}"]

    errors: list[str] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0]
                if root not in ALLOWED_IMPORTS or _has_banned_part(alias.name):
                    errors.append(f"Banned import: {alias.name}")

        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if (
                node.level > 0
                or module.split(".")[0] not in ALLOWED_IMPORTS
                or _has_banned_part(module)
            ):
                errors.append(f"Banned import: {'.' * node.level}{module}")
            else:
                for alias in node.names:
                    if alias.name in BANNED_NAMES:
                        errors.append(f"Banned import: {module}.{alias.name}")

        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in BANNED_CALLS:
                errors.append(f"Banned call: {node.func.id}()")

        elif isinstance(node, ast.Attribute):
            if node.attr.startswith("__") or node.attr in BANNED_NAMES:
                errors.append(f"Banned attribute access: {node.attr}")

        elif isinstance(node, ast.Name):
            if node.id.startswith("__"):
                errors.append(f"Banned name: {node.id}")

    return errors


def format_errors(errors: list[str]) -> str:
    """Format errors as a message suitable for the repair step."""
    if len(errors) == 1 and errors[0].startswith("SyntaxError"):
        return errors[0]

    lines = "\n".join(f"- {e}" for e in errors)
    return (
        "Generated code was rejected by the safety check:\n"
        f"{lines}\n"
        "Use only the 'cadquery' and 'math' modules. "
        "Do not use file access, eval/exec, cq.exporters, cq.importers or dunder attributes."
    )
