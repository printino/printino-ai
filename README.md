### PrintinoAI

Printino is an agentic system for 3D printing.

### Running

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run python -m printino.main
```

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
