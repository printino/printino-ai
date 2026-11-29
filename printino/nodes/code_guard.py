"""Static check of LLM-generated CAD code before it is executed.

This is a cheap guard, not a sandbox: it blocks the obvious ways to read secrets,
touch files or run other programs. Running the code in an isolated container with
no network is still required before other users can reach this feature.
"""

import ast

ALLOWED_IMPORTS = frozenset({"cadquery", "math"})

# Builtins that can run code, touch files or reach around the other checks.
FORBIDDEN_CALLS = frozenset(
    {
        "__import__",
        "breakpoint",
        "compile",
        "delattr",
        "eval",
        "exec",
        "getattr",
        "globals",
        "input",
        "locals",
        "open",
        "setattr",
        "vars",
    }
)

# CadQuery methods that read or write files (exporters, importers, exportStl, save, ...).
FILE_ACCESS_PREFIXES = ("export", "import", "save")


def check_cad_code(code: str) -> list[str]:
    """Return the reasons the code may not run; an empty list means it passed."""

    try:
        tree = ast.parse(code)
    except SyntaxError as error:
        return [f"Syntax error on line {error.lineno}: {error.msg}"]

    problems = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            modules = [node.module or ""]
        else:
            modules = []

        for module in modules:
            if module.split(".")[0] not in ALLOWED_IMPORTS:
                problems.append(
                    f"Line {node.lineno}: import of '{module}' is not allowed "
                    f"(allowed: {', '.join(sorted(ALLOWED_IMPORTS))})."
                )

        if isinstance(node, ast.Name):
            if node.id in FORBIDDEN_CALLS or node.id.startswith("__"):
                problems.append(f"Line {node.lineno}: use of '{node.id}' is not allowed.")

        if isinstance(node, ast.Attribute):
            if node.attr.startswith("__"):
                problems.append(f"Line {node.lineno}: attribute '{node.attr}' is not allowed.")
            elif node.attr.lower().startswith(FILE_ACCESS_PREFIXES):
                problems.append(
                    f"Line {node.lineno}: '{node.attr}' reads or writes files; "
                    "the application handles STL export."
                )

    return problems
