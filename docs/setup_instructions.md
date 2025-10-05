# Setup Instructions

1. Install Python 3.11 or newer.
2. Create a virtual environment:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```
4. Copy `env.example` to `.env` and fill in API credentials for OpenAI, Figma, and Etsy.
5. Run the smoke test pipeline:
   ```powershell
   python -m pytest
   python -m scripts.generate_planner --theme boho --pages weekly goals notes --skip-etsy
   ```
6. Configure optional system packages:
   - Install Cairo (optional) to enable high fidelity SVG to PDF conversion.
   - Install Poppler (optional) for `pdf2image` to render PDF previews in mockups.

Logs and outputs are written to `logs/` and `output/` respectively.
