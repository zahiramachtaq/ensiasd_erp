# -*- coding: utf-8 -*-
"""
Convertit report/RAPPORT_ERP_ENSIASD.md en HTML prêt à imprimer (A4).

Usage :
    py -3 scripts/build_report.py

Produit : report/rapport.html
Ensuite : ouvrir le HTML dans un navigateur et « Imprimer > Enregistrer en PDF »,
ou utiliser le rendu PDF automatique si un navigateur Chromium est disponible
(voir README).
"""

from __future__ import annotations

from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
MD = ROOT / "report" / "RAPPORT_ERP_ENSIASD.md"
OUT = ROOT / "report" / "rapport.html"

CSS = """
@page { size: A4; margin: 16mm 15mm 16mm 15mm; }
* { box-sizing: border-box; }
body {
  font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
  font-size: 10.5pt; line-height: 1.45; color: #1e2530; margin: 0 auto;
  max-width: 190mm; padding: 9mm 0;
}
h1 { font-size: 22pt; color: #1f4e78; border-bottom: 3px solid #1f4e78;
     padding-bottom: 6px; margin: 0 0 4px; }
h2 { font-size: 15.5pt; color: #1f4e78; margin-top: 22px;
     border-bottom: 1px solid #c9d6e3; padding-bottom: 3px; page-break-after: avoid; }
h3 { font-size: 12.5pt; color: #2e5c8a; margin-top: 16px; page-break-after: avoid; }
h1 + h2 { border: none; color: #37474f; font-size: 14pt; margin-top: 2px; }
p { margin: 6px 0; text-align: justify; }
ul, ol { margin: 6px 0 6px 20px; }
li { margin: 2px 0; }
table {
  border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 8.8pt;
  page-break-inside: avoid;
}
th, td { border: 1px solid #b9c6d3; padding: 4px 6px; vertical-align: top; }
th { background: #1f4e78; color: #fff; font-weight: 600; text-align: left; }
tbody tr:nth-child(even) { background: #f2f6fa; }
code {
  font-family: Consolas, "Courier New", monospace; font-size: 8.8pt;
  background: #eef2f6; padding: 1px 4px; border-radius: 3px;
}
pre {
  background: #f6f8fa; border: 1px solid #d6dee6; border-radius: 4px;
  padding: 8px 10px; font-size: 8.4pt; line-height: 1.3; overflow-x: auto;
  page-break-inside: avoid;
}
pre code { background: none; padding: 0; }
blockquote {
  border-left: 4px solid #ff9f40; background: #fff7ed; margin: 10px 0;
  padding: 6px 12px; color: #5a4a30;
}
blockquote p { margin: 0; }
hr { border: none; border-top: 1px solid #d6dee6; margin: 16px 0; }
strong { color: #102a43; }
a { color: #1f6fb2; text-decoration: none; }
"""


def main() -> None:
    text = MD.read_text(encoding="utf-8")
    body = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "sane_lists", "toc", "attr_list"],
    )
    html = (
        "<!DOCTYPE html>\n<html lang=\"fr\">\n<head>\n"
        "<meta charset=\"utf-8\">\n"
        "<title>Rapport ERP ENSIASD</title>\n"
        f"<style>{CSS}</style>\n</head>\n<body>\n{body}\n</body>\n</html>\n"
    )
    OUT.write_text(html, encoding="utf-8")
    print(f"[OK] {OUT} ({len(html)} caracteres)")


if __name__ == "__main__":
    main()
