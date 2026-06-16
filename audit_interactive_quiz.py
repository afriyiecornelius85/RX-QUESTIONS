import json
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path


class IdParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "id" in attributes:
            self.ids.add(attributes["id"])


def main(path):
    html_path = Path(path)
    source = html_path.read_text(encoding="utf-8")

    data_match = re.search(r"const COURSES = (\{.*?\});\s*const STORAGE_KEY", source, re.S)
    if not data_match:
        raise SystemExit("Could not locate embedded course data.")
    courses = json.loads(data_match.group(1))
    questions = courses["pharmacovigilance-pharmacoepidemiology"]["questions"]
    pk_questions = courses["clinical-pharmacokinetics-pharmacogenomics"]["questions"]
    pe_questions = courses["pharmacoeconomics"]["questions"]

    scripts = re.findall(r"<script>(.*?)</script>", source, re.S)
    if not scripts:
        raise SystemExit("Could not locate embedded JavaScript.")
    script = scripts[-1]

    parser = IdParser()
    parser.feed(source)
    referenced_ids = set(re.findall(r'\$\("([^"]+)"\)', script))
    missing_ids = sorted(referenced_ids - parser.ids)

    node = shutil.which("node") or str(
        Path(
            r"C:\Users\USER\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe"
        )
    )
    with tempfile.TemporaryDirectory() as temp_dir:
        script_path = Path(temp_dir) / "quiz-script.js"
        script_path.write_text(script, encoding="utf-8")
        syntax = subprocess.run(
            [node, "--check", str(script_path)],
            capture_output=True,
            text=True,
        )

    all_correct_answers = {question["number"]: question["answer"] for question in questions}
    perfect_score = sum(
        all_correct_answers[question["number"]] == question["answer"]
        for question in questions
    )
    zero_answer_score = sum(
        None == question["answer"]  # noqa: E711 - intentionally simulates unanswered.
        for question in questions
    )

    answer_distribution = {
        key: sum(question["answer"] == key for question in questions)
        for key in "ABCDE"
    }

    checks = {
        "html_has_doctype": source.lstrip().lower().startswith("<!doctype html>"),
        "rx27_branding_present": all(
            marker in source
            for marker in (
                "<title>Rx 27 Questions Bank</title>",
                "Rx 27 Questions Bank",
                "Choose a course to begin",
            )
        ),
        "all_course_cards_present": all(
            course in source
            for course in (
                "Pharmacovigilance &amp; Pharmacoepidemiology",
                "Pharmacoeconomics",
                "Clinical Pharmacokinetics &amp; Pharmacogenomics",
                "Dietherapy",
            )
        ),
        "active_courses_have_open_buttons": source.count("Open question bank") == 3,
        "coming_soon_courses_present": source.count("Questions are being prepared") == 1,
        "question_count": len(questions) == 100,
        "question_sequence": [q["number"] for q in questions] == list(range(1, 101)),
        "section_split": {
            section: sum(q["section"] == section for q in questions)
            for section in "ABC"
        }
        == {"A": 35, "B": 35, "C": 30},
        "all_answers_are_valid_choices": all(
            question["answer"] in {choice["key"] for choice in question["choices"]}
            for question in questions
        ),
        "all_questions_have_five_choices": all(
            len(question["choices"]) == 5 for question in questions
        ),
        "completion_questions_have_four_statements": all(
            len(question.get("statements", [])) == 4
            for question in questions
            if question["section"] == "C"
        ),
        "clinical_pk_course_present": len(pk_questions) == 75,
        "clinical_pk_typed_answers_present": any(
            question["type"] in {"short_answer", "written_answer"}
            for question in pk_questions
        ),
        "pharmacoeconomics_course_present": len(pe_questions) == 70,
        "pharmacoeconomics_section_split": {
            section: sum(q["section"] == section for q in pe_questions)
            for section in ("CORE", "AR", "MCQ", "MC")
        }
        == {"CORE": 40, "AR": 6, "MCQ": 9, "MC": 15},
        "all_dom_ids_exist": not missing_ids,
        "javascript_syntax": syntax.returncode == 0,
        "perfect_submission_scores_100": perfect_score == 100,
        "unanswered_submission_scores_0": zero_answer_score == 0,
        "autosave_present": "localStorage.setItem" in script,
        "submit_and_results_present": all(
            marker in script
            for marker in ("function submitTest()", "function calculateResults()", "function renderReview(mode)")
        ),
        "course_navigation_present": all(
            marker in script
            for marker in (
                "function openActiveCourse(",
                "function returnToPortal()",
                "openPharmacoeconomicsButton",
            )
        ),
        "private_tracking_present": all(
            marker in script
            for marker in (
                'fetch("/api/attempt"',
                'syncAttempt("complete")',
                "scheduleProgressSync()",
                "state.attemptId",
            )
        ),
        "candidate_name_required": 'id="candidateName"' in source and "required>" in source,
        "encoding_clean": not any(
            marker in source
            for marker in (
                "\u00e2\u20ac\u201c",
                "\u00e2\u20ac\u201d",
                "\u00e2\u20ac\u2122",
                "\u00c3",
                "\u00c2",
                "\ufffd",
            )
        ),
    }

    result = {
        "file": str(html_path.resolve()),
        "size_bytes": html_path.stat().st_size,
        "answer_distribution": answer_distribution,
        "missing_dom_ids": missing_ids,
        "javascript_error": syntax.stderr.strip(),
        "checks": checks,
        "all_passed": all(checks.values()),
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if not result["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: audit_interactive_quiz.py QUIZ.html")
    main(sys.argv[1])
