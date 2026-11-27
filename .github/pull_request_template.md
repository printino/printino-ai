<!-- PR title: feature: add CAD generation agent with STL validation and auto-repair -->

## What

Adds the first version of the CAD agent (LangGraph + Gemini + CadQuery). It turns a natural language description of an object into a 3D printable STL file and checks it against a printer profile.

Pipeline:

`requirements → cad_generator → stl_export → validator → (repair → stl_export …)`

- **requirements** *(temporary)*: Gemini structured output (`CADRequirements`) extracts dimensions, wall thickness, holes, tolerance and missing information. See "Planned architecture changes": this step will move out of the CAD agent.
- **cad_generator**: Gemini writes CadQuery code. The code is cleaned and normalized (`llm_utils.py`), and the call has retry with exponential backoff.
- **stl_export**: runs the generated code in a separate subprocess (60 s timeout) and exports `output/model.stl`.
- **validator** *(will likely become an agent)*: uses `trimesh` to check watertightness, winding, volume, bounding box vs. requested dimensions and fit on the Bambu Lab A1 build plate (256 mm cube, 3 mm margin). Status: `PRINTABLE` / `REVIEW_REQUIRED` / `NOT_PRINTABLE`.
- **repair**: sends the failed code and the error back to Gemini. Maximum 3 automatic attempts.
- Test suite with 10 prompts (nut, washer, pipe sleeve, adapter, coaster, phone stand, cable clip, storage box, spacer, organizer). Results are saved per test in `output/test_results/<name>/` (requirements, code, STL, validation report).

## Why

We need an agent that creates printable models from text, without a manual CAD step. Validation is done with real measurements from the exported STL (not by the LLM), and a repair loop fixes common CadQuery errors automatically.

Latest run of the test suite: 7/10 passed (`PRINTABLE` or `REVIEW_REQUIRED`). Gemini ignores `temperature=0` on the current model, so results vary between runs.

## Planned architecture changes

This PR is the first stage. The target is a multi-agent setup where each agent has one responsibility:

- **Requirements step leaves the CAD agent.** `requirements.py` will be replaced: the CAD agent will receive already structured data (the `CADRequirements` schema) as input and will no longer parse free text. A separate agent will own the step from user prompt to state (extracting requirements, detecting missing information, asking clarifying questions) and pass the result to the CAD agent.
- **Validator becomes an agent as well (likely).** The validator will be wrapped in its own agent that decides what to do with the results (accept, send to repair, or report to the user) and can check more features. The measurements themselves stay deterministic (`trimesh` tools), the agent only interprets them. We keep the rule that pass/fail is based on measurements from the STL, not on LLM judgement.
- The CAD agent keeps `cad_generator → stl_export → repair`, with a clear input contract (requirements) and output contract (STL + code + validation report), so the other agents can be developed and tested independently.

## How to test

1. Create a virtual environment and install dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Create `.env` in the repository root:
   ```
   GOOGLE_API_KEY=<your key>
   GEMINI_MODEL=<model name>
   ```
3. From the `printino/` directory run the full test suite:
   ```bash
   python run_all_tests_first_stage.py
   ```
   Check the summary at the end and the per-test output in `output/test_results/`.
4. Optionally open `output/test_results/<test>/model.stl` in Bambu Studio or any STL viewer and compare it with the prompt ([https://3dviewer.net/](https://3dviewer.net/)).

## Checklist

- [x] PR title follows `<type>: <message>` (chore / fix / feature)

## TODO

Add more checks to `validator.py`:
- Material compatibility (warn for ABS / ASA / PC / PA on the A1)
- Wall thickness check (minimum 0.8 mm for a 0.4 mm nozzle)
- Degenerate faces
- Connected components check (separate bodies as warning)

Architecture:
- Replace `requirements.py` with a structured input to the CAD agent (prompt → state handled by a separate agent).
- Wrap the validator in its own agent.

Current limitations:
- Bed adhesion and first-layer contact have not been verified.
- Overhang and support analysis has not been performed.
- Final print settings must be checked in Bambu Studio.
- The validator checks only the bounding box and mesh validity. It does not verify features like hole depth, hole count or requested wall thickness.

Known issues from the latest test run:
- `hexagonal_nut`: repair does not manage to fix the CadQuery `polygon()` call.
- `storage_box`: ends as `NOT_PRINTABLE` after 3 repair attempts.
- `phone_stand`: a syntax error in the generated code raises an exception instead of going to repair.