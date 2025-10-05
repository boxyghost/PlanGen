from __future__ import annotations

from pathlib import Path
from typing import Iterable

from pypdf import PdfWriter


def combine_pdfs(pdf_paths: Iterable[Path], output_path: Path) -> Path:
    writer = PdfWriter()
    for pdf_path in pdf_paths:
        writer.append(str(pdf_path))
    with output_path.open('wb') as output_file:
        writer.write(output_file)
    writer.close()
    return output_path
