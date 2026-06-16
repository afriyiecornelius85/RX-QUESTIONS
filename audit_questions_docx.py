import json
import re
import sys
import zipfile
from pathlib import Path

from docx import Document


def main(path):
    docx_path = Path(path)
    checks = {}

    with zipfile.ZipFile(docx_path) as package:
        bad_member = package.testzip()
        checks["zip_package_valid"] = bad_member is None
        document_xml = package.read("word/document.xml").decode("utf-8")
        footer_xml = "\n".join(
            package.read(name).decode("utf-8")
            for name in package.namelist()
            if name.startswith("word/footer") and name.endswith(".xml")
        )

    document = Document(docx_path)
    paragraphs = document.paragraphs
    texts = [paragraph.text for paragraph in paragraphs]
    full_text = "\n".join(texts)

    main_questions = [
        paragraph.text
        for paragraph in paragraphs
        if re.match(r"^\d{1,3}\.\s", paragraph.text)
        and not paragraph.paragraph_format.left_indent
    ]
    question_numbers = [int(re.match(r"^(\d+)\.", text).group(1)) for text in main_questions]

    checks["paragraph_count"] = len(paragraphs) == 504
    checks["question_count"] = len(main_questions) == 100
    checks["question_sequence"] = question_numbers == list(range(1, 101))
    checks["section_a_present"] = "SECTION A: ASSERTION & REASON QUESTIONS" in full_text
    checks["section_b_present"] = "SECTION B: MULTIPLE CHOICE QUESTIONS" in full_text
    checks["section_c_present"] = "SECTION C: MULTIPLE COMPLETION QUESTIONS" in full_text
    checks["answer_key_present"] = "ANSWER KEY" in full_text
    checks["answer_key_complete"] = "100-E" in full_text
    checks["encoding_clean"] = not any(
        marker in full_text
        for marker in (
            "\u00e2\u20ac\u201c",
            "\u00e2\u20ac\u201d",
            "\u00e2\u20ac\u2122",
            "\u00c3",
            "\u00c2",
            "\ufffd",
        )
    )
    checks["page_field_present"] = " PAGE " in footer_xml
    checks["footer_label_present"] = (
        "Pharmacoepidemiology &amp; Pharmacovigilance" in footer_xml
        or "Pharmacoepidemiology & Pharmacovigilance" in footer_xml
    )

    section = document.sections[0]
    checks["letter_page_size"] = (
        round(section.page_width.inches, 2) == 8.5
        and round(section.page_height.inches, 2) == 11.0
    )
    checks["expected_margins"] = (
        round(section.top_margin.inches, 3) == 1.0
        and round(section.bottom_margin.inches, 3) == 1.0
        and round(section.left_margin.inches, 3) == 0.875
        and round(section.right_margin.inches, 3) == 0.875
    )
    checks["section_page_breaks"] = document_xml.count('w:pageBreakBefore') >= 3

    result = {
        "file": str(docx_path.resolve()),
        "size_bytes": docx_path.stat().st_size,
        "main_question_count": len(main_questions),
        "first_question": main_questions[0] if main_questions else None,
        "last_question": main_questions[-1] if main_questions else None,
        "checks": checks,
        "all_passed": all(checks.values()),
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if not result["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: audit_questions_docx.py OUTPUT.docx")
    main(sys.argv[1])
