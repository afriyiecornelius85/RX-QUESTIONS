import json
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor, Twips


def repair_text(text):
    if not isinstance(text, str):
        return text
    try:
        repaired = text.encode("cp1252").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return text
    suspicious = ("\u00e2", "\u00c3", "\u00c2", "\u00f0\u0178")
    if sum(text.count(marker) for marker in suspicious) > sum(
        repaired.count(marker) for marker in suspicious
    ):
        return repaired
    return text


def set_run_font(run, name, size_half_points, color=None, bold=None, italic=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    if size_half_points is not None:
        run.font.size = Pt(size_half_points / 2)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_bottom_border(paragraph, border):
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = p_pr.find(qn("w:pBdr"))
    if p_bdr is None:
        p_bdr = OxmlElement("w:pBdr")
        p_pr.append(p_bdr)
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), border.get("style", "single"))
    bottom.set(qn("w:sz"), str(border.get("size", 6)))
    bottom.set(qn("w:space"), str(border.get("space", 1)))
    bottom.set(qn("w:color"), border.get("color", "2E4057"))
    p_bdr.append(bottom)


def add_page_field(paragraph):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instruction, separate, text, end])
    set_run_font(run, "Arial", 18, color="666666")


def paragraph_text(paragraph_model):
    options = paragraph_model.get("options", {})
    return "".join(
        repair_text(child.get("options", {}).get("text", ""))
        for child in options.get("children", [])
    )


def is_question(text):
    return bool(re.match(r"^\d{1,3}\.\s", text))


def is_option(paragraph_model):
    options = paragraph_model.get("options", {})
    text = paragraph_text(paragraph_model)
    return bool(options.get("indent", {}).get("left")) and bool(
        re.match(r"^(?:[A-E]\.|[1-4]\.)\s", text)
    )


def add_footer(section):
    footer = section.footer
    table = footer.add_table(rows=1, cols=2, width=Inches(6.75))
    table.autofit = False
    table.columns[0].width = Inches(5.75)
    table.columns[1].width = Inches(1.0)
    for cell in table.rows[0].cells:
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        tc_pr = cell._tc.get_or_add_tcPr()
        tc_borders = OxmlElement("w:tcBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            element = OxmlElement(f"w:{edge}")
            element.set(qn("w:val"), "nil")
            tc_borders.append(element)
        tc_pr.append(tc_borders)

    left = table.cell(0, 0).paragraphs[0]
    left.paragraph_format.space_after = Pt(0)
    run = left.add_run("Pharmacoepidemiology & Pharmacovigilance")
    set_run_font(run, "Arial", 18, color="666666")

    right = table.cell(0, 1).paragraphs[0]
    right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    right.paragraph_format.space_after = Pt(0)
    add_page_field(right)


def build(model_path, output_path):
    model = json.loads(Path(model_path).read_text(encoding="utf-8"))
    doc = Document()

    source_section = model["sections"][0]
    page = source_section.get("properties", {}).get("page", {})
    section = doc.sections[0]
    section.start_type = WD_SECTION.NEW_PAGE
    size = page.get("size", {})
    margins = page.get("margin", {})
    section.page_width = Twips(size.get("width", 12240))
    section.page_height = Twips(size.get("height", 15840))
    section.top_margin = Twips(margins.get("top", 1440))
    section.right_margin = Twips(margins.get("right", 1260))
    section.bottom_margin = Twips(margins.get("bottom", 1440))
    section.left_margin = Twips(margins.get("left", 1260))
    section.footer_distance = Inches(0.45)

    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
    normal.font.size = Pt(12)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.08

    core = doc.core_properties
    core.title = "Pharmacoepidemiology & Pharmacovigilance - 100 Objective Questions"
    core.subject = "Assertion and Reason, Multiple Choice, and Multiple Completion"
    core.author = "Generated from QUESTIONS.js"
    core.keywords = "pharmacoepidemiology, pharmacovigilance, objective questions"

    add_footer(section)

    children = source_section.get("children", [])
    texts = [paragraph_text(item) for item in children]
    section_heading_count = 0

    for index, paragraph_model in enumerate(children):
        options = paragraph_model.get("options", {})
        text = texts[index]
        paragraph = doc.add_paragraph()
        fmt = paragraph.paragraph_format

        alignment = options.get("alignment")
        if alignment == "center":
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif alignment == "right":
            paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        elif alignment == "justified":
            paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        else:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT

        spacing = options.get("spacing", {})
        if "before" in spacing:
            fmt.space_before = Twips(spacing["before"])
        if "after" in spacing:
            fmt.space_after = Twips(spacing["after"])
        if "line" in spacing:
            fmt.line_spacing = spacing["line"] / 240

        indent = options.get("indent", {})
        if "left" in indent:
            fmt.left_indent = Twips(indent["left"])

        is_section_heading = text.startswith("SECTION ") or text == "ANSWER KEY"
        if is_section_heading:
            section_heading_count += 1
            fmt.keep_with_next = True
            if section_heading_count > 1:
                fmt.page_break_before = True

        next_model = children[index + 1] if index + 1 < len(children) else None
        if is_question(text) and next_model is not None and is_option(next_model):
            fmt.keep_with_next = True
        if is_option(paragraph_model):
            next_is_option = next_model is not None and is_option(next_model)
            fmt.keep_with_next = next_is_option
        fmt.widow_control = True

        for child in options.get("children", []):
            run_options = child.get("options", {})
            run = paragraph.add_run(repair_text(run_options.get("text", "")))
            set_run_font(
                run,
                run_options.get("font", "Arial"),
                run_options.get("size", 24),
                color=run_options.get("color"),
                bold=run_options.get("bold"),
                italic=run_options.get("italics"),
            )

        border = options.get("border", {}).get("bottom")
        if border:
            add_bottom_border(paragraph, border)

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output)

    question_count = sum(
        1
        for item, text in zip(children, texts)
        if is_question(text) and not item.get("options", {}).get("indent", {}).get("left")
    )
    return len(children), question_count


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: build_questions_docx.py MODEL.json OUTPUT.docx")
    paragraphs, questions = build(sys.argv[1], sys.argv[2])
    print(f"Created document with {paragraphs} paragraphs and {questions} questions.")
