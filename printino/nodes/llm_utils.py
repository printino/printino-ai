import ast
import re


def clean_code(code: str) -> str:
    if not isinstance(code, str):
        raise TypeError("CAD code must be a string.")

    code = code.strip()

    code = re.sub(r"^```(?:python)?\s*", "", code, flags=re.IGNORECASE)
    code = re.sub(r"\s*```$", "", code)

    return code.strip()


def normalize_cad_code(code: str) -> str:
    code = clean_code(code)

    match = re.search(
        r"^\s*import\s+cadquery\s+as\s+([A-Za-z_]\w*)",
        code,
        flags=re.MULTILINE,
    )

    if match:
        alias = match.group(1)

        if alias != "cq":
            code = re.sub(
                rf"\b{re.escape(alias)}\b",
                "cq",
                code,
            )

    elif re.search(r"^\s*import\s+cadquery\s*$", code, re.MULTILINE):
        code = re.sub(
            r"^\s*import\s+cadquery\s*$",
            "import cadquery as cq",
            code,
            flags=re.MULTILINE,
        )

    elif not re.search(
        r"^\s*import\s+cadquery",
        code,
        flags=re.MULTILINE,
    ):
        code = "import cadquery as cq\n\n" + code

    try:
        tree = ast.parse(code)
    except SyntaxError:
        return code

    assigned_names = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            value_text = ast.unparse(node.value)

            if "Workplane" in value_text or "cq." in value_text:
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        assigned_names.append(target.id)

        elif isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name):
                value_text = ast.unparse(node.value) if node.value else ""

                if "Workplane" in value_text or "cq." in value_text:
                    assigned_names.append(node.target.id)

    if not re.search(r"^\s*result\s*=", code, flags=re.MULTILINE):
        if assigned_names:
            candidate = assigned_names[-1]
            code += f"\n\nresult = {candidate}\n"

    return code
