### PrintinoAI

Printino is an agentic system for 3D printing.

### Running

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run python -m printino.main
```

### Web app (MVP)

The UI runs against a **mocked** API: the chat is scripted, runs replay a fixed step
sequence and serve sample STLs from `printino/backend/fixtures/`. There is no sign-in
and no LLM or CAD work per request. The chat's output is the real
`printino.cad.spec.CadSpec`.

Requires Node 20+ as well as uv. Run each in its own terminal from the repository root:

```bash
uv sync --all-packages --all-groups
uv run fastapi dev printino/backend/main.py      # API on http://127.0.0.1:8000

cd printino/frontend && npm install && npm run dev   # app on http://localhost:5173
```

Add `?scenario=review`, `?scenario=not_printable`, `?scenario=failed` or
`?scenario=printable` to the app URL to see the other outcomes (default: one repair,
then printable).

Tests:

```bash
uv run --package backend pytest printino/backend
cd printino/frontend && npm test -- --run && npm run lint && npm run build
```

If `CadSpec` changes, regenerate the schema snapshot the frontend types are checked against:

```bash
uv run python -c "import json;from printino.cad.spec import CadSpec;print(json.dumps(CadSpec.model_json_schema(),indent=2,sort_keys=True))" > printino/backend/tests/cadspec.schema.json
```

The sample STLs are made once with `uv run python printino/backend/scripts/make_fixture.py`.

### Linting & formatting

[Ruff](https://docs.astral.sh/ruff/) is installed as a dev dependency (included by `uv sync`).

```bash
uv run ruff check .          # lint
uv run ruff check . --fix    # lint and auto-fix
uv run ruff format .         # format
```

### Contributing

PR titles must follow the format `<type>: <message>`, where `<type>` is one of:

- `chore` - maintenance, tooling, dependencies, config
- `fix` - bug fixes
- `feature` - new functionality

Example: `chore: add readme`

#### Pull request requirements

- Fill in the PR template (What / Why / How to test).
- Lint and formatting must pass: `uv run ruff check .` and `uv run ruff format --check .`
- Keep PRs focused: one logical change per PR.
