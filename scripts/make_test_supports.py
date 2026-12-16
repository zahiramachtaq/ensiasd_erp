# -*- coding: utf-8 -*-
"""Génère des supports de cours de test dans tous les formats pris en charge.

Usage : py -3 scripts/make_test_supports.py
"""
from pathlib import Path

from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

BASE = Path(__file__).resolve().parent.parent
SAMPLES = BASE / "samples"
SAMPLES.mkdir(exist_ok=True)


def register_font():
    """Register a Unicode font able to render French accents."""
    candidates = [
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("C:/Windows/Fonts/calibri.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for path in candidates:
        if path.exists():
            try:
                pdfmetrics.registerFont(TTFont("UnicodeFont", str(path)))
                return "UnicodeFont"
            except Exception:
                continue
    return "Helvetica"


def make_pdf(source_txt: Path, target_pdf: Path, title: str):
    font = register_font()
    lines = source_txt.read_text(encoding="utf-8").splitlines()

    # Wrap long lines to page width.
    wrapped = []
    for line in lines:
        if len(line) <= 95:
            wrapped.append(line)
            continue
        words, current = line.split(), ""
        for word in words:
            if len(current) + len(word) + 1 > 95:
                wrapped.append(current)
                current = word
            else:
                current = f"{current} {word}".strip()
        if current:
            wrapped.append(current)

    c = canvas.Canvas(str(target_pdf), pagesize=A4)
    width, height = A4
    y = height - 60
    c.setFont(font, 18)
    c.drawString(50, y, title)
    y -= 30
    c.setFont(font, 10)
    for line in wrapped:
        if y < 60:
            c.showPage()
            y = height - 60
            c.setFont(font, 10)
        c.drawString(50, y, line)
        y -= 14
    c.save()
    print(f"  PDF  -> {target_pdf.name}")


def make_docx(source_txt: Path, target_docx: Path):
    doc = Document()
    for line in source_txt.read_text(encoding="utf-8").splitlines():
        if line.strip():
            doc.add_paragraph(line)
    doc.save(str(target_docx))
    print(f"  DOCX -> {target_docx.name}")


def make_md(source_txt: Path, target_md: Path):
    lines = source_txt.read_text(encoding="utf-8").splitlines()
    out = []
    for line in lines:
        stripped = line.strip()
        if stripped[:2] in {"1.", "2.", "3.", "4.", "5.", "6."}:
            out.append("## " + stripped)
        elif stripped:
            out.append(stripped)
        else:
            out.append("")
    target_md.write_text("\n".join(out), encoding="utf-8")
    print(f"  MD   -> {target_md.name}")


def make_csv(source_txt: Path, target_csv: Path):
    rows = [l.strip() for l in source_txt.read_text(encoding="utf-8").splitlines() if l.strip()]
    import csv

    with target_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["section", "contenu"])
        for idx, row in enumerate(rows, 1):
            writer.writerow([f"Ligne {idx}", row])
    print(f"  CSV  -> {target_csv.name}")


def make_image_only_pdf(target: Path):
    """PDF ne contenant aucune couche de texte (cas d'erreur / OCR absent)."""
    font = register_font()
    c = canvas.Canvas(str(target), pagesize=A4)
    c.setFont(font, 14)
    c.drawCentredString(297, 500, "SUPPORT SCANNE - IMAGE UNIQUEMENT")
    c.drawCentredString(297, 470, "(Aucun texte extractible - necessite OCR)")
    c.save()
    print(f"  PDF  -> {target.name} (avec texte, voir variante image)")


def main():
    print("Generation des supports de test :")
    python_txt = SAMPLES / "cours_python.txt"
    bdd_txt = SAMPLES / "cours_bdd.txt"
    erp_txt = SAMPLES / "cours_erp.txt"

    make_pdf(python_txt, SAMPLES / "cours_python.pdf", "Programmation Python - Chapitre 1")
    make_pdf(bdd_txt, SAMPLES / "cours_bdd.pdf", "Bases de donnees relationnelles")
    make_pdf(erp_txt, SAMPLES / "cours_erp.pdf", "ERP et integration")

    make_docx(python_txt, SAMPLES / "cours_python.docx")
    make_md(python_txt, SAMPLES / "cours_python.md")
    make_csv(python_txt, SAMPLES / "cours_python.csv")

    # Unsupported format and empty content (negative scenarios).
    (SAMPLES / "support_inconnu.xyz").write_text("Contenu de test.", encoding="utf-8")
    (SAMPLES / "support_vide.txt").write_text("   \n  \n", encoding="utf-8")
    print("  TXT  -> support_vide.txt, XYZ -> support_inconnu.xyz")


if __name__ == "__main__":
    main()
