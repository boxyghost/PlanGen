# Repository Guidelines
## Project Structure & Module Organization
- `scripts/` houses automation entry points such as `generate_planner.py`, `generate_spec.py`, `fill_figma_template.py`, `export_pdf.py`, `generate_mockup.py`, and `upload_to_etsy.py`.
- `scripts/services/` contains HTTP clients (OpenAI, etc.); `scripts/utils/` centralizes helpers like `slugify`.
- `templates/` stores Figma-derived SVG or JSON assets grouped by planner type.
- `themes/` contains palette JSON files consumed during generation.
- `content/` bundles prompt fragments and reusable text snippets.
- `tests/` mirrors the scripts package; create `test_<module>.py` files with pytest fixtures.
- `output/` and `logs/` are transient; keep them git-ignored but structured as documented in `Initial Plans/deliverables.txt`.
- `docs/` holds setup and usage references that contributors should extend when workflows change.

## Build, Test, and Development Commands
- `python -m venv .venv` followed by `.venv\Scripts\Activate.ps1` to create and activate the virtual environment.
- `pip install -r requirements.txt` installs runtime and tooling dependencies; update the file when adding imports.
- `python -m scripts.generate_planner --theme boho --pages weekly notes goals` runs the end-to-end planner pipeline.
- `python -m scripts.generate_spec --theme pastel --sections weekly goals` inspects content generation without rendering assets.
- `pytest` executes the test suite; use `pytest tests/integration` for Etsy or Figma API exercises that hit live services.

## Coding Style & Naming Conventions
- Target Python 3.11; use 4-space indentation, snake_case for modules and functions, PascalCase for classes, and ALL_CAPS for constants.
- Annotate public functions with type hints and docstrings; favor dataclasses for structured configs.
- Run `ruff check .` and `black .` before opening a PR to enforce linting and formatting.

## Testing Guidelines
- Unit tests live beside their targets under `tests/unit`; integration tests go in `tests/integration`.
- Name files `test_<area>.py` and mark network-dependent cases with `@pytest.mark.integration`.
- Maintain >= 85% coverage on core automation modules; measure with `pytest --cov=scripts --cov=themes`.
- Record fixtures and API cassettes in `tests/fixtures/`; redact secrets before committing.

## Commit & Pull Request Guidelines
- Follow Conventional Commits (`feat:`, `fix:`, `chore:`, etc.) supplemented with a brief subject under 65 characters.
- Scope each PR narrowly, include context, test evidence, and screenshots of generated planners or mockups when relevant.
- Link issues or planner specs in the description and call out any manual steps required post-merge.

## Security & Configuration Tips
- Store credentials in `.env` using keys `OPENAI_API_KEY`, `FIGMA_TOKEN`, `ETSY_API_KEY`, `ETSY_API_SECRET`, `ETSY_ACCESS_TOKEN`, and `ETSY_REDIRECT_URI`; commit an `env.example` template.
- Never upload actual planner exports or mockups; share sample outputs via secure storage if review is required.
- Rotate API tokens quarterly and document ownership in `SECURITY.md`.
