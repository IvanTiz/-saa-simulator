"""Extract the text of local PDFs into a temporary folder outside the repository (spec 024).

Third-party study material (practice sets, books) is copyrighted: its text must never be written
inside the repository. This helper runs `pdftotext -layout` into `tempfile.mkdtemp()` and returns
the text per file; callers print only aggregate numbers.
"""
import shutil
import subprocess
import tempfile
from pathlib import Path


def pdf_texts(paths):
    """Return {pdf name: text} for the given PDF files or folders (non-recursive). Empty if unavailable."""
    if not shutil.which("pdftotext"):
        print("pdftotext non disponibile: analisi locale saltata")
        return {}
    pdfs = []
    for p in map(Path, paths):
        if p.is_dir():
            pdfs += sorted(p.glob("*.pdf"))
        elif p.suffix.lower() == ".pdf" and p.exists():
            pdfs.append(p)
    if not pdfs:
        return {}
    tmp = Path(tempfile.mkdtemp(prefix="saa-pdftext-"))
    out = {}
    try:
        for i, pdf in enumerate(pdfs):
            txt = tmp / f"{i}.txt"
            subprocess.run(["pdftotext", "-layout", str(pdf), str(txt)], check=False, capture_output=True)
            if txt.exists():
                out[pdf.name] = txt.read_text(encoding="utf-8", errors="replace")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return out
