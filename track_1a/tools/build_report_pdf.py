"""Render the final Markdown report with readable A4 typesetting.

Install requirements-report.txt in a separate tooling environment. No network.
"""
import argparse
import hashlib
from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def inline(text):
    text = escape(text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<link href="\2" color="#155d8b">\1</link>', text)
    text = re.sub(r"`([^`]+)`", r'<font name="Courier" size="9">\1</font>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    return text


def main():
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    import reportlab
    from pypdf import PdfReader
    import json

    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "Lets Find Out_Report.pdf")
    args = parser.parse_args()
    fonts = Path(reportlab.__file__).parent / "fonts"
    for name, filename in [("Vera", "Vera.ttf"), ("Vera-Bold", "VeraBd.ttf"), ("Vera-Italic", "VeraIt.ttf"), ("Vera-BoldItalic", "VeraBI.ttf")]:
        pdfmetrics.registerFont(TTFont(name, str(fonts / filename)))
    pdfmetrics.registerFontFamily("Vera", normal="Vera", bold="Vera-Bold", italic="Vera-Italic", boldItalic="Vera-BoldItalic")
    styles = getSampleStyleSheet()
    body = ParagraphStyle("ReportBody", fontName="Vera", fontSize=10.5, leading=14.5, spaceAfter=7, alignment=TA_LEFT)
    title = ParagraphStyle("ReportTitle", parent=body, fontName="Vera-Bold", fontSize=18, leading=23, spaceAfter=13, keepWithNext=True)
    section = ParagraphStyle("ReportSection", parent=body, fontName="Vera-Bold", fontSize=13.5, leading=18, spaceBefore=12, spaceAfter=6, keepWithNext=True)
    subsection = ParagraphStyle("ReportSubsection", parent=section, fontSize=11.5, leading=16, spaceBefore=8)
    cell = ParagraphStyle("ReportCell", parent=body, fontSize=9, leading=12, spaceAfter=0)
    story = []
    lines = (ROOT / "technical_report.md").read_text(encoding="utf-8-sig").splitlines()
    paragraph = []
    tables = []

    def flush():
        if paragraph:
            story.append(Paragraph(inline(" ".join(paragraph)), body))
            paragraph.clear()

    def table_flush():
        if not tables:
            return
        rows = [[Paragraph(inline(v.strip()), cell) for v in line.strip().strip("|").split("|")] for line in tables if not re.fullmatch(r"[| :\-]+", line)]
        width = A4[0] - 36 * mm
        table = Table(rows, colWidths=[width * x for x in [0.19, 0.31, 0.24, 0.26]], repeatRows=1, hAlign="LEFT")
        table.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eff5")), ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#adbcc8")), ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
        story.extend([table, Spacer(1, 9)])
        tables.clear()

    for line in lines + [""]:
        if line.startswith("|"):
            flush()
            tables.append(line)
            continue
        table_flush()
        if not line.strip():
            flush()
        elif line.startswith("#"):
            flush()
            if line == "## References":
                story.append(PageBreak())
            level = len(line) - len(line.lstrip("#"))
            story.append(Paragraph(inline(line.lstrip("# ")), title if level == 1 else section if level == 2 else subsection))
        elif line.endswith("  "):
            flush()
            story.append(Paragraph(inline(line.strip()), body))
        elif re.match(r"^\d+\. ", line):
            flush()
            story.append(Paragraph(inline(line), body))
        else:
            paragraph.append(line)

    def footer(canvas, doc):
        canvas.setFont("Vera", 8)
        canvas.setFillColor(colors.HexColor("#52616b"))
        canvas.drawString(18 * mm, 12 * mm, "Lets Find Out | HackApertus Track 1A | 16 October 2026")
        canvas.drawRightString(A4[0] - 18 * mm, 12 * mm, str(doc.page))

    doc = SimpleDocTemplate(str(args.output), pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm, topMargin=17 * mm, bottomMargin=19 * mm, title="Lets Find Out — HackApertus Track 1A Technical Report", author="Goutham Muralikrishnan", pageCompression=1)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    pdf = PdfReader(args.output)
    reference_pages = [i for i, page in enumerate(pdf.pages) if "References" in page.extract_text()]
    assert reference_pages, "References missing"
    body_pages = reference_pages[0]
    assert body_pages <= 6, f"Body exceeds six pages: {body_pages}"
    assert all(page.extract_text().strip() for page in pdf.pages), "Empty page"
    result = {"path": args.output.name, "pages": len(pdf.pages), "body_pages": body_pages, "reference_pages": len(pdf.pages) - body_pages, "body_font_pt": 10.5, "table_font_pt": 9, "readable_with_pypdf": True, "markdown_sha256": hashlib.sha256((ROOT / "technical_report.md").read_bytes()).hexdigest(), "pdf_sha256": hashlib.sha256(args.output.read_bytes()).hexdigest(), "visual_review": "pending"}
    (ROOT / "docs/submission_packaging/pdf_validation.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
