# Usage Examples

## Generate a Planner
```powershell
python -m scripts.generate_planner --theme pastel --pages weekly goals todo --skip-etsy
```
- Reads palette from `themes/pastel.json`.
- Builds content using OpenAI when credentials are present, otherwise uses the static prompt bank.
- Renders SVG pages in `output/planners/` and merges them into `output/planners/pastel_planner.pdf`.
- Creates a mockup preview in `output/mockups/`.

## Inspect Planner Spec
```powershell
python -m scripts.generate_spec
```
- Prints the generated planner specification for the default theme and sections.

## Lint and Format
```powershell
ruff check .
black .
```

## Run Tests with Coverage
```powershell
python -m pytest --cov=scripts
```

## Sync Templates from Figma
```powershell
python -m scripts.generate_planner --theme boho --pages weekly goals notes --skip-etsy
```
- When `FIGMA_TOKEN` and `FIGMA_FILE_KEY` are set, missing section templates are pulled from matching Figma frames and saved to `templates/remote/` automatically.
- Frame names should match the section names (e.g., `Weekly Overview`) so the downloader can locate them.
- Local `.svg.jinja` files still take priority, allowing you to mix Figma layouts with dynamic Jinja content.
