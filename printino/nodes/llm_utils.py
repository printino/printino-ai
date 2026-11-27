import ast
import re

# Scopes whose assignments are NOT visible at module level.
_SCOPE_NODES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)

# Names that mark an expression as CadQuery geometry.
_CADQUERY_NAMES = {"cq", "cadquery", "Workplane", "Sketch", "Assembly", "Solid", "Compound"}

# Bare expressions that must never be turned into `result = ...`.
_IGNORED_CALLS = {"print", "show_object", "show", "debug"}


def extract_text(response) -> str:
    """Iz odgovora Gemini pridobi besedilo, ne glede na obliko content."""

    content = getattr(response, "content", response)

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts = []

        for block in content:
            if isinstance(block, str):
                parts.append(block)

            elif isinstance(block, dict):
                if block.get("type") == "text":
                    parts.append(block.get("text", ""))

            elif hasattr(block, "text"):
                parts.append(block.text)

        return "\n".join(parts)

    if isinstance(content, dict):
        if "text" in content:
            return str(content["text"])

    raise TypeError(f"LLM response does not contain usable text. Response type: {type(content)}")


def clean_code(code: str) -> str:
    """Odstrani Markdown ograje in očisti CAD-kodo."""

    if not isinstance(code, str):
        raise TypeError("CAD code must be a string.")

    code = code.strip()

    # Odstrani začetno in končno Markdown ograjo.
    code = re.sub(r"^```(?:python)?\s*", "", code, flags=re.IGNORECASE)
    code = re.sub(r"\s*```$", "", code)

    return code.strip()


# ---------------------------------------------------------------------------
# Helpers for finding the final geometry
# ---------------------------------------------------------------------------


def _walk_module_scope(node: ast.AST):
    """Yield nodes at module level, without entering functions or classes."""

    for child in ast.iter_child_nodes(node):
        yield child

        if not isinstance(child, _SCOPE_NODES):
            yield from _walk_module_scope(child)


def _assigned_names(node: ast.AST) -> list[str]:
    if isinstance(node, ast.Assign):
        targets = node.targets
    elif isinstance(node, (ast.AnnAssign, ast.AugAssign)):
        targets = [node.target]
    else:
        return []

    return [target.id for target in targets if isinstance(target, ast.Name)]


def _referenced_names(node: ast.AST) -> set[str]:
    return {child.id for child in ast.walk(node) if isinstance(child, ast.Name)}


def _defines_result(tree: ast.Module) -> bool:
    return any("result" in _assigned_names(node) for node in _walk_module_scope(tree))


def _trailing_expression(tree: ast.Module, geometry: set[str]) -> str | None:
    """If the code ends with a bare geometry expression, return its source."""

    if not tree.body or not isinstance(tree.body[-1], ast.Expr):
        return None

    value = tree.body[-1].value

    if isinstance(value, ast.Constant):
        return None

    if (
        isinstance(value, ast.Call)
        and isinstance(value.func, ast.Name)
        and value.func.id in _IGNORED_CALLS
    ):
        return None

    if _referenced_names(value) & (_CADQUERY_NAMES | geometry):
        return ast.unparse(value)

    return None


def _find_result_expression(tree: ast.Module) -> str | None:
    """Guess which module-level expression is the finished part.

    Only module-level assignments are considered. A name counts as geometry if
    its value uses CadQuery or another geometry name. Names that are used to
    build another geometry name (e.g. `base` in `final = base.union(lid)`) are
    intermediate, so the last geometry name that is NOT an input is preferred.
    """

    geometry: list[str] = []
    used: set[str] = set()

    for node in _walk_module_scope(tree):
        names = _assigned_names(node)
        value = getattr(node, "value", None)

        if not names or value is None:
            continue

        refs = _referenced_names(value)

        if isinstance(node, ast.AugAssign):
            refs |= set(names)

        if not (refs & _CADQUERY_NAMES or refs & set(geometry)):
            continue

        used |= refs & (set(geometry) - set(names))

        for name in names:
            if name in geometry:
                geometry.remove(name)

            geometry.append(name)

    expression = _trailing_expression(tree, set(geometry))

    if expression:
        return expression

    candidates = [name for name in geometry if name not in used]

    if candidates:
        return candidates[-1]

    return geometry[-1] if geometry else None


# ---------------------------------------------------------------------------
# Normalization
# ---------------------------------------------------------------------------


def normalize_cad_code(code: str) -> str:
    """Poenoti CadQuery uvoz in zagotovi spremenljivko result."""

    code = clean_code(code)

    # Uvoz CadQuery vedno poimenuj cq.
    match = re.search(
        r"^[ \t]*import\s+cadquery\s+as\s+([A-Za-z_]\w*)[ \t]*$",
        code,
        flags=re.MULTILINE,
    )

    if match:
        alias = match.group(1)

        if alias != "cq":
            # Rename only attribute access (`alias.`), never a bare word,
            # so short aliases like `c` cannot corrupt unrelated names.
            code = re.sub(rf"(?<![\w.]){re.escape(alias)}\.", "cq.", code)
            code = code.replace(match.group(0), "import cadquery as cq", 1)

    elif re.search(r"^[ \t]*import\s+cadquery[ \t]*$", code, re.MULTILINE):
        # Keep `cadquery.` usages working and add the `cq` alias as well.
        code = re.sub(
            r"^[ \t]*import\s+cadquery[ \t]*$",
            "import cadquery\nimport cadquery as cq",
            code,
            count=1,
            flags=re.MULTILINE,
        )

    elif not re.search(r"^\s*import\s+cadquery", code, flags=re.MULTILINE):
        code = "import cadquery as cq\n\n" + code

    # Če model ni ustvaril spremenljivke result, jo poskusi določiti.
    try:
        tree = ast.parse(code)
    except SyntaxError:
        # The safety check in the STL step reports the syntax error to repair.
        return code

    if _defines_result(tree):
        return code

    expression = _find_result_expression(tree)

    if expression:
        code = code.rstrip() + f"\n\nresult = {expression}\n"

    return code
