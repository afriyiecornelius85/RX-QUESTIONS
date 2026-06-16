import html
import json
import re
import sys
from pathlib import Path


SOURCE_MODEL = Path("questions-model.json")
CLINICAL_PK_COURSE = Path("clinical-pk-course.json")
PHARMACOECONOMICS_COURSE = Path("pharmacoeconomics-course.json")
OUTPUT_HTML = Path("Pharmacoepidemiology_Interactive_Test.html")
EXTRA_OUTPUT_HTML = (Path("netlify-site/index.html"),)
COURSE_DATA_OUTPUT = Path("netlify-site/lib/course-data.generated.js")


AR_CHOICES = [
    ("A", "Both statements are TRUE, and the second statement IS a correct explanation of the first."),
    ("B", "Both statements are TRUE, but the second statement is NOT a correct explanation of the first."),
    ("C", "The first statement is TRUE, but the second statement is FALSE."),
    ("D", "The first statement is FALSE, but the second statement is TRUE."),
    ("E", "Both statements are FALSE."),
]

MC_CHOICES = [
    ("A", "1, 2 and 3 only"),
    ("B", "1 and 3 only"),
    ("C", "2 and 4 only"),
    ("D", "4 only"),
    ("E", "All of the above (1, 2, 3 and 4)"),
]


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


def paragraph_text(item):
    return "".join(
        repair_text(child.get("options", {}).get("text", ""))
        for child in item.get("options", {}).get("children", [])
    ).strip()


def parse_answer_key(texts):
    start = texts.index("ANSWER KEY")
    answer_text = " ".join(texts[start + 1 :])
    pairs = re.findall(r"\b(\d{1,3})-([A-E])\b", answer_text)
    answers = {int(number): answer for number, answer in pairs}
    if sorted(answers) != list(range(1, 101)):
        raise ValueError("Could not parse a complete 1-100 answer key.")
    return answers


def strip_prefix(text, pattern):
    return re.sub(pattern, "", text, count=1).strip()


def parse_questions(model):
    children = model["sections"][0]["children"]
    texts = [paragraph_text(item) for item in children]
    answers = parse_answer_key(texts)
    questions = []

    for index, text in enumerate(texts):
        match = re.match(r"^(\d{1,3})\.\s+(.*)", text)
        if not match:
            continue
        item = children[index]
        if item.get("options", {}).get("indent", {}).get("left"):
            continue

        number = int(match.group(1))
        if not 1 <= number <= 100:
            continue
        prompt = match.group(2).strip()

        if number <= 35:
            question = {
                "number": number,
                "section": "A",
                "sectionTitle": "Assertion & Reason",
                "type": "assertion_reason",
                "prompt": prompt,
                "choices": [{"key": key, "text": label} for key, label in AR_CHOICES],
                "answer": answers[number],
            }
        elif number <= 70:
            options = []
            cursor = index + 1
            while cursor < len(texts):
                option_match = re.match(r"^([A-E])\.\s+(.*)", texts[cursor])
                if not option_match:
                    break
                options.append(
                    {"key": option_match.group(1), "text": option_match.group(2).strip()}
                )
                cursor += 1
            if len(options) != 5:
                raise ValueError(f"Question {number} did not have five options.")
            question = {
                "number": number,
                "section": "B",
                "sectionTitle": "Multiple Choice",
                "type": "multiple_choice",
                "prompt": prompt,
                "choices": options,
                "answer": answers[number],
            }
        else:
            statements = []
            cursor = index + 1
            while cursor < len(texts):
                statement_match = re.match(r"^([1-4])\.\s+(.*)", texts[cursor])
                if not statement_match:
                    break
                statements.append(
                    {
                        "number": int(statement_match.group(1)),
                        "text": statement_match.group(2).strip(),
                    }
                )
                cursor += 1
            if len(statements) != 4:
                raise ValueError(f"Question {number} did not have four statements.")

            # The source keyed Q95 as B (1 and 3 only), but its original order made
            # statements 1 and 2 correct. Swap 2 and 3 so the keyed combination is valid.
            if number == 95:
                statements[1], statements[2] = statements[2], statements[1]
                for position, statement in enumerate(statements, start=1):
                    statement["number"] = position

            question = {
                "number": number,
                "section": "C",
                "sectionTitle": "Multiple Completion",
                "type": "multiple_completion",
                "prompt": prompt,
                "statements": statements,
                "choices": [{"key": key, "text": label} for key, label in MC_CHOICES],
                "answer": answers[number],
            }

        questions.append(question)

    if [question["number"] for question in questions] != list(range(1, 101)):
        raise ValueError("Question parsing did not produce the complete 1-100 sequence.")
    return questions


def section_counts(questions):
    counts = {}
    for question in questions:
        key = question["section"]
        counts[key] = counts.get(key, 0) + 1
    return counts


def build_pharmacovigilance_course(questions):
    return {
        "id": "pharmacovigilance-pharmacoepidemiology",
        "title": "Pharmacovigilance & Pharmacoepidemiology",
        "shortTitle": "Pharmacovigilance",
        "icon": "PV",
        "statusLabel": f"{len(questions)} questions",
        "description": "Assertion & Reason, Multiple Choice, and Multiple Completion questions with instant scoring.",
        "startEyebrow": "Interactive 100-question test",
        "startLead": "Complete the three sections at your own pace. Your answers are saved in this browser, and your marks are shown only after you submit the test.",
        "features": [
            {"value": "35", "label": "Assertion & Reason questions"},
            {"value": "35", "label": "Single-best-answer questions"},
            {"value": "30", "label": "Multiple Completion questions"},
        ],
        "questions": questions,
    }


def load_courses(pharmacovigilance_questions):
    clinical_pk = json.loads(CLINICAL_PK_COURSE.read_text(encoding="utf-8"))
    pharmacoeconomics = json.loads(PHARMACOECONOMICS_COURSE.read_text(encoding="utf-8"))
    courses = [
        build_pharmacovigilance_course(pharmacovigilance_questions),
        pharmacoeconomics,
        clinical_pk,
        {
            "id": "dietherapy",
            "title": "Dietherapy",
            "shortTitle": "Dietherapy",
            "icon": "DT",
            "statusLabel": "Coming soon",
            "description": "This course space is ready. Questions and answer keys will be added when supplied.",
            "comingSoon": True,
        },
    ]
    return {course["id"]: course for course in courses}


HTML_TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Rx 27 Questions Bank</title>
  <style>
    :root {
      --ink: #172033;
      --muted: #667085;
      --navy: #183153;
      --blue: #245b92;
      --teal: #147d7a;
      --paper: #ffffff;
      --canvas: #eef3f7;
      --line: #d7e0e8;
      --soft: #f6f8fb;
      --correct: #157347;
      --correct-bg: #eaf7ef;
      --wrong: #b42318;
      --wrong-bg: #fff0ee;
      --warning: #9a6700;
      --shadow: 0 16px 40px rgba(24, 49, 83, 0.12);
    }

    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
      margin: 0;
      min-height: 100vh;
      color: var(--ink);
      background:
        radial-gradient(circle at top left, rgba(36, 91, 146, 0.12), transparent 32rem),
        var(--canvas);
      font-family: Arial, Helvetica, sans-serif;
      line-height: 1.5;
    }

    button, input, textarea { font: inherit; }
    button { cursor: pointer; }
    .hidden { display: none !important; }

    .shell {
      width: min(1180px, calc(100% - 32px));
      margin: 0 auto;
      padding: 28px 0 48px;
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 20px;
      color: var(--navy);
      font-weight: 700;
      letter-spacing: 0.02em;
    }

    .brand-mark {
      display: grid;
      width: 42px;
      height: 42px;
      place-items: center;
      border-radius: 12px;
      color: white;
      background: linear-gradient(135deg, var(--blue), var(--teal));
      box-shadow: 0 8px 20px rgba(36, 91, 146, 0.2);
    }

    .brand-mark svg {
      display: block;
      width: 26px;
      height: 26px;
    }

    .panel {
      background: var(--paper);
      border: 1px solid rgba(215, 224, 232, 0.9);
      border-radius: 22px;
      box-shadow: var(--shadow);
    }

    .portal {
      padding: clamp(26px, 5vw, 54px);
    }

    .portal-header {
      display: flex;
      align-items: end;
      justify-content: space-between;
      gap: 24px;
      margin-bottom: 30px;
    }

    .portal-header h1 {
      margin-bottom: 10px;
    }

    .portal-stat {
      flex: 0 0 auto;
      padding: 14px 18px;
      border: 1px solid #b9d8d6;
      border-radius: 14px;
      color: var(--teal);
      background: #edf9f8;
      text-align: center;
    }

    .portal-stat strong {
      display: block;
      color: var(--navy);
      font-size: 1.35rem;
    }

    .portal-stat span {
      color: var(--muted);
      font-size: 0.82rem;
    }

    .course-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
    }

    .course-card {
      position: relative;
      display: flex;
      min-height: 230px;
      flex-direction: column;
      padding: 24px;
      overflow: hidden;
      border: 1px solid var(--line);
      border-radius: 18px;
      background: var(--soft);
    }

    .course-card::after {
      content: "";
      position: absolute;
      right: -36px;
      bottom: -48px;
      width: 150px;
      height: 150px;
      border-radius: 50%;
      background: rgba(36, 91, 146, 0.07);
    }

    .course-card.active {
      border-color: #8bb7b4;
      background: linear-gradient(145deg, #ffffff, #eef9f8);
      box-shadow: 0 12px 28px rgba(20, 125, 122, 0.1);
    }

    .course-card.coming-soon {
      background: #f7f8fa;
    }

    .course-icon {
      display: grid;
      width: 48px;
      height: 48px;
      place-items: center;
      margin-bottom: 18px;
      border-radius: 14px;
      color: white;
      background: linear-gradient(135deg, var(--blue), var(--teal));
      font-weight: 800;
    }

    .coming-soon .course-icon {
      color: var(--blue);
      background: #e7eef6;
    }

    .course-status {
      position: absolute;
      top: 18px;
      right: 18px;
      z-index: 1;
      padding: 5px 10px;
      border-radius: 99px;
      color: var(--muted);
      background: white;
      font-size: 0.74rem;
      font-weight: 800;
      letter-spacing: 0.03em;
      text-transform: uppercase;
    }

    .active .course-status {
      color: var(--correct);
      background: var(--correct-bg);
    }

    .course-card h2 {
      position: relative;
      z-index: 1;
      max-width: 88%;
      margin: 0 0 8px;
      color: var(--navy);
      font-size: 1.25rem;
      line-height: 1.28;
    }

    .course-card p {
      position: relative;
      z-index: 1;
      margin: 0 0 20px;
      color: var(--muted);
      font-size: 0.92rem;
    }

    .course-card button,
    .course-card .course-note {
      position: relative;
      z-index: 1;
      align-self: flex-start;
      margin-top: auto;
    }

    .course-note {
      color: var(--muted);
      font-size: 0.85rem;
      font-weight: 700;
    }

    .start-card {
      max-width: 820px;
      margin: 5vh auto 0;
      padding: clamp(28px, 5vw, 58px);
    }

    .eyebrow {
      color: var(--teal);
      font-size: 0.82rem;
      font-weight: 800;
      letter-spacing: 0.12em;
      text-transform: uppercase;
    }

    h1 {
      max-width: 760px;
      margin: 10px 0 14px;
      color: var(--navy);
      font-size: clamp(2rem, 5vw, 3.7rem);
      line-height: 1.05;
      letter-spacing: -0.035em;
    }

    .lead {
      max-width: 700px;
      margin: 0 0 28px;
      color: var(--muted);
      font-size: 1.08rem;
    }

    .feature-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
      margin: 26px 0;
    }

    .feature {
      padding: 16px;
      border: 1px solid var(--line);
      border-radius: 14px;
      background: var(--soft);
    }

    .feature strong {
      display: block;
      margin-bottom: 3px;
      color: var(--navy);
      font-size: 1.1rem;
    }

    .feature span { color: var(--muted); font-size: 0.9rem; }

    .field-label {
      display: block;
      margin: 24px 0 8px;
      color: var(--navy);
      font-weight: 700;
    }

    .name-input {
      width: 100%;
      padding: 14px 16px;
      border: 1px solid #bdcad7;
      border-radius: 12px;
      outline: none;
      transition: border-color 0.2s, box-shadow 0.2s;
    }

    .name-input:focus {
      border-color: var(--blue);
      box-shadow: 0 0 0 4px rgba(36, 91, 146, 0.12);
    }

    .primary, .secondary, .ghost, .danger {
      min-height: 46px;
      padding: 11px 18px;
      border-radius: 12px;
      border: 1px solid transparent;
      font-weight: 700;
    }

    .primary {
      color: white;
      background: linear-gradient(135deg, var(--blue), var(--teal));
      box-shadow: 0 8px 18px rgba(36, 91, 146, 0.18);
    }

    .secondary {
      color: var(--navy);
      background: white;
      border-color: var(--line);
    }

    .ghost {
      color: var(--blue);
      background: #edf4fb;
    }

    .danger {
      color: white;
      background: #b42318;
    }

    .start-actions { display: flex; gap: 12px; margin-top: 22px; }

    .course-back {
      margin-bottom: 20px;
    }

    .quiz-layout {
      display: grid;
      grid-template-columns: minmax(0, 1fr) 280px;
      gap: 20px;
      align-items: start;
    }

    .quiz-main { min-width: 0; }

    .quiz-header {
      position: sticky;
      top: 12px;
      z-index: 5;
      margin-bottom: 16px;
      padding: 15px 18px;
      background: rgba(255, 255, 255, 0.94);
      backdrop-filter: blur(12px);
    }

    .header-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
    }

    .candidate {
      overflow: hidden;
      color: var(--navy);
      font-weight: 700;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .progress-copy { color: var(--muted); font-size: 0.92rem; }

    .progress-track {
      height: 8px;
      margin-top: 12px;
      overflow: hidden;
      border-radius: 99px;
      background: #e7edf3;
    }

    .progress-bar {
      height: 100%;
      width: 0;
      border-radius: inherit;
      background: linear-gradient(90deg, var(--blue), var(--teal));
      transition: width 0.25s ease;
    }

    .question-card { padding: clamp(22px, 4vw, 40px); }

    .question-meta {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
      margin-bottom: 18px;
    }

    .pill {
      display: inline-flex;
      align-items: center;
      min-height: 28px;
      padding: 4px 10px;
      border-radius: 99px;
      font-size: 0.8rem;
      font-weight: 800;
    }

    .pill-section { color: var(--blue); background: #e9f2fb; }
    .pill-number { color: var(--teal); background: #e8f6f5; }

    .question-prompt {
      margin: 0 0 24px;
      color: var(--navy);
      font-size: clamp(1.15rem, 2.4vw, 1.5rem);
      line-height: 1.45;
    }

    .statement-list {
      display: grid;
      gap: 9px;
      margin: -5px 0 24px;
      padding: 16px;
      border-left: 4px solid var(--teal);
      border-radius: 0 12px 12px 0;
      background: var(--soft);
    }

    .statement { display: grid; grid-template-columns: 28px 1fr; gap: 8px; }
    .statement strong { color: var(--teal); }

    .choices { display: grid; gap: 11px; }

    .choice {
      display: grid;
      grid-template-columns: 34px minmax(0, 1fr);
      gap: 12px;
      align-items: start;
      padding: 14px 16px;
      border: 1px solid var(--line);
      border-radius: 14px;
      background: white;
      transition: border-color 0.16s, background 0.16s, transform 0.16s;
    }

    .choice:hover {
      transform: translateY(-1px);
      border-color: #8fb0cf;
      background: #f9fbfd;
    }

    .choice input { position: absolute; opacity: 0; pointer-events: none; }

    .choice-key {
      display: grid;
      width: 32px;
      height: 32px;
      place-items: center;
      border: 1px solid #adc0d1;
      border-radius: 9px;
      color: var(--blue);
      background: var(--soft);
      font-weight: 800;
    }

    .choice.selected {
      border-color: var(--blue);
      background: #eef6fd;
      box-shadow: 0 0 0 2px rgba(36, 91, 146, 0.08);
    }

    .choice.selected .choice-key {
      color: white;
      border-color: var(--blue);
      background: var(--blue);
    }

    .question-context {
      display: grid;
      gap: 10px;
      margin: -8px 0 22px;
      padding: 16px;
      border: 1px solid var(--line);
      border-radius: 14px;
      background: var(--soft);
      color: var(--muted);
      font-size: 0.94rem;
    }

    .question-context p { margin: 0; }

    .data-table {
      width: 100%;
      border-collapse: collapse;
      overflow: hidden;
      border-radius: 10px;
      background: white;
      font-size: 0.9rem;
    }

    .data-table th,
    .data-table td {
      padding: 9px 10px;
      border: 1px solid var(--line);
      text-align: left;
    }

    .data-table th {
      color: var(--navy);
      background: #eef5fb;
      font-weight: 800;
    }

    .short-answer-area {
      display: grid;
      gap: 8px;
      margin-top: 16px;
    }

    .short-answer-area label {
      color: var(--navy);
      font-weight: 800;
    }

    .short-answer-area textarea {
      width: 100%;
      min-height: 132px;
      resize: vertical;
      padding: 13px 15px;
      border: 1px solid #bdcad7;
      border-radius: 14px;
      outline: none;
      line-height: 1.45;
    }

    .short-answer-area textarea:focus {
      border-color: var(--blue);
      box-shadow: 0 0 0 4px rgba(36, 91, 146, 0.12);
    }

    .question-actions {
      display: flex;
      justify-content: space-between;
      gap: 12px;
      margin-top: 28px;
    }

    .action-group { display: flex; gap: 10px; }

    .navigator {
      position: sticky;
      top: 12px;
      padding: 20px;
    }

    .navigator h2 {
      margin: 0 0 4px;
      color: var(--navy);
      font-size: 1rem;
    }

    .nav-summary {
      margin-bottom: 14px;
      color: var(--muted);
      font-size: 0.85rem;
    }

    .question-grid {
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      gap: 7px;
      max-height: 58vh;
      overflow: auto;
      padding: 2px;
    }

    .nav-number {
      aspect-ratio: 1;
      border: 1px solid var(--line);
      border-radius: 8px;
      color: var(--muted);
      background: white;
      font-size: 0.8rem;
      font-weight: 700;
    }

    .nav-number.current {
      color: white;
      border-color: var(--navy);
      background: var(--navy);
    }

    .nav-number.answered:not(.current) {
      color: var(--teal);
      border-color: #91ccc8;
      background: #e8f6f5;
    }

    .nav-number.flagged:not(.current) {
      box-shadow: inset 0 -4px 0 #e4a11b;
    }

    .legend {
      display: grid;
      gap: 7px;
      margin: 16px 0;
      color: var(--muted);
      font-size: 0.82rem;
    }

    .legend-row { display: flex; align-items: center; gap: 8px; }
    .dot { width: 11px; height: 11px; border-radius: 3px; border: 1px solid var(--line); }
    .dot-answered { background: #e8f6f5; border-color: #91ccc8; }
    .dot-current { background: var(--navy); border-color: var(--navy); }
    .dot-flagged { background: #e4a11b; border-color: #e4a11b; }
    .navigator .primary { width: 100%; }

    .modal-backdrop {
      position: fixed;
      inset: 0;
      z-index: 20;
      display: grid;
      place-items: center;
      padding: 20px;
      background: rgba(16, 28, 45, 0.62);
    }

    .modal {
      width: min(520px, 100%);
      padding: 28px;
      border-radius: 18px;
      background: white;
      box-shadow: 0 30px 80px rgba(0, 0, 0, 0.25);
    }

    .modal h2 { margin: 0 0 8px; color: var(--navy); }
    .modal p { color: var(--muted); }
    .modal-actions { display: flex; justify-content: flex-end; gap: 10px; margin-top: 22px; }

    .results-card { padding: clamp(24px, 5vw, 50px); }

    .score-hero {
      display: grid;
      grid-template-columns: 190px 1fr;
      gap: 32px;
      align-items: center;
      padding-bottom: 32px;
      border-bottom: 1px solid var(--line);
    }

    .score-ring {
      display: grid;
      width: 180px;
      height: 180px;
      place-items: center;
      border-radius: 50%;
      background: conic-gradient(var(--teal) var(--score-angle), #dfe8ee 0);
      position: relative;
    }

    .score-ring::before {
      content: "";
      position: absolute;
      width: 140px;
      height: 140px;
      border-radius: 50%;
      background: white;
    }

    .score-ring-content { position: relative; text-align: center; }
    .score-ring strong { display: block; color: var(--navy); font-size: 2rem; }
    .score-ring span { color: var(--muted); font-size: 0.86rem; }

    .result-title {
      margin: 0 0 8px;
      color: var(--navy);
      font-size: clamp(1.8rem, 4vw, 3rem);
      line-height: 1.08;
    }

    .result-copy { color: var(--muted); font-size: 1.05rem; }

    .result-sync {
      min-height: 22px;
      margin-top: 10px;
      color: var(--teal);
      font-size: 0.9rem;
      font-weight: 700;
    }

    .breakdown {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
      margin: 26px 0;
    }

    .breakdown-card {
      padding: 16px;
      border: 1px solid var(--line);
      border-radius: 14px;
      background: var(--soft);
    }

    .breakdown-card span { display: block; color: var(--muted); font-size: 0.82rem; }
    .breakdown-card strong { color: var(--navy); font-size: 1.3rem; }

    .result-actions { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 30px; }

    .review-title {
      margin: 34px 0 14px;
      color: var(--navy);
      font-size: 1.35rem;
    }

    .review-list { display: grid; gap: 12px; }

    .review-item {
      padding: 18px;
      border: 1px solid var(--line);
      border-left-width: 5px;
      border-radius: 14px;
      background: white;
    }

    .review-item.correct { border-left-color: var(--correct); background: var(--correct-bg); }
    .review-item.wrong { border-left-color: var(--wrong); background: var(--wrong-bg); }

    .review-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 8px;
    }

    .review-head strong { color: var(--navy); }
    .review-status { font-size: 0.82rem; font-weight: 800; }
    .correct .review-status { color: var(--correct); }
    .wrong .review-status { color: var(--wrong); }
    .review-prompt { margin: 0 0 9px; }
    .review-answer { color: var(--muted); font-size: 0.92rem; }
    .review-answer b { color: var(--ink); }

    .empty-warning {
      margin-top: 10px;
      color: var(--warning);
      font-size: 0.9rem;
      font-weight: 700;
    }

    @media (max-width: 880px) {
      .feature-grid, .breakdown { grid-template-columns: 1fr; }
      .course-grid { grid-template-columns: 1fr; }
      .portal-header { align-items: flex-start; flex-direction: column; }
      .quiz-layout { grid-template-columns: 1fr; }
      .navigator { position: static; order: -1; }
      .question-grid { grid-template-columns: repeat(10, 1fr); max-height: none; }
      .score-hero { grid-template-columns: 1fr; text-align: center; }
      .score-ring { margin: 0 auto; }
    }

    @media (max-width: 560px) {
      .shell { width: min(100% - 20px, 1180px); padding-top: 14px; }
      .brand { margin-left: 4px; }
      .question-grid { grid-template-columns: repeat(5, 1fr); }
      .header-row { align-items: flex-start; }
      .question-actions { flex-direction: column; }
      .action-group { display: grid; grid-template-columns: 1fr 1fr; }
      .question-actions > button, .action-group button { width: 100%; }
      .choice { padding: 12px; }
      .modal-actions { flex-direction: column-reverse; }
      .modal-actions button { width: 100%; }
    }

    @media print {
      body { background: white; }
      .brand, #portalScreen, #startScreen, #quizScreen, .result-actions { display: none !important; }
      #resultsScreen { display: block !important; }
      .panel { box-shadow: none; border: 0; }
      .shell { width: 100%; padding: 0; }
      .review-item { break-inside: avoid; }
    }
  </style>
</head>
<body>
  <main class="shell">
    <div class="brand">
      <div class="brand-mark" aria-hidden="true">
        <svg viewBox="0 0 24 24" focusable="false">
          <path d="M9.25 3.75h5.5v5.5h5.5v5.5h-5.5v5.5h-5.5v-5.5h-5.5v-5.5h5.5z" fill="currentColor"/>
        </svg>
      </div>
      <div>Rx 27 Questions Bank</div>
    </div>

    <section id="portalScreen" class="panel portal">
      <div class="portal-header">
        <div>
          <div class="eyebrow">Pharmacy course assessments</div>
          <h1>Choose a course to begin</h1>
          <p class="lead">Practice course questions, track your progress, and see your marks immediately after each assessment.</p>
        </div>
        <div class="portal-stat">
          <strong>4 courses</strong>
          <span>More question banks coming</span>
        </div>
      </div>

      <div class="course-grid">
        <article class="course-card active">
          <span class="course-status">100 questions</span>
          <div class="course-icon" aria-hidden="true">PV</div>
          <h2>Pharmacovigilance &amp; Pharmacoepidemiology</h2>
          <p>Assertion &amp; Reason, Multiple Choice, and Multiple Completion questions with instant scoring.</p>
          <button id="openPharmacovigilanceButton" class="primary" type="button">Open question bank</button>
        </article>

        <article class="course-card active">
          <span class="course-status">70 questions</span>
          <div class="course-icon" aria-hidden="true">PE</div>
          <h2>Pharmacoeconomics</h2>
          <p>Core worked questions plus a representative sampled PHM507 objective set with instant scoring.</p>
          <button id="openPharmacoeconomicsButton" class="primary" type="button">Open question bank</button>
        </article>

        <article class="course-card active">
          <span class="course-status">75 questions</span>
          <div class="course-icon" aria-hidden="true">PK</div>
          <h2>Clinical Pharmacokinetics &amp; Pharmacogenomics</h2>
          <p>Case calculations, typed final answers, objective questions, and integration items with instant scoring.</p>
          <button id="openClinicalPkButton" class="primary" type="button">Open question bank</button>
        </article>

        <article class="course-card coming-soon">
          <span class="course-status">Coming soon</span>
          <div class="course-icon" aria-hidden="true">DT</div>
          <h2>Dietherapy</h2>
          <p>This course space is ready. Questions and answer keys will be added when supplied.</p>
          <span class="course-note">Questions are being prepared</span>
        </article>
      </div>
    </section>

    <section id="startScreen" class="panel start-card hidden">
      <button id="backFromStartButton" class="secondary course-back" type="button">Back to courses</button>
      <div id="startEyebrow" class="eyebrow"></div>
      <h1 id="startTitle"></h1>
      <p id="startLead" class="lead"></p>

      <div id="featureGrid" class="feature-grid"></div>

      <label class="field-label" for="candidateName">Candidate name</label>
      <input id="candidateName" class="name-input" type="text" maxlength="80" placeholder="Enter your name" required>
      <div class="start-actions">
        <button id="startButton" class="primary" type="button">Start test</button>
        <button id="resumeButton" class="secondary hidden" type="button">Resume saved test</button>
      </div>
    </section>

    <section id="quizScreen" class="hidden">
      <div class="quiz-layout">
        <div class="quiz-main">
          <header class="panel quiz-header">
            <div class="header-row">
              <div>
                <div id="candidateDisplay" class="candidate"></div>
                <div id="sectionDisplay" class="progress-copy"></div>
              </div>
              <div id="progressDisplay" class="progress-copy"></div>
            </div>
            <div class="progress-track" aria-hidden="true">
              <div id="progressBar" class="progress-bar"></div>
            </div>
          </header>

          <article class="panel question-card">
            <div class="question-meta">
              <span id="questionSection" class="pill pill-section"></span>
              <span id="questionNumber" class="pill pill-number"></span>
            </div>
            <h2 id="questionPrompt" class="question-prompt"></h2>
            <div id="questionContext" class="question-context hidden"></div>
            <div id="statementList" class="statement-list hidden"></div>
            <div id="choices" class="choices"></div>
            <div id="shortAnswerArea" class="short-answer-area hidden">
              <label for="shortAnswerInput">Final answer</label>
              <textarea id="shortAnswerInput" rows="5" placeholder="Type your final answer"></textarea>
            </div>
            <div id="unansweredNote" class="empty-warning hidden">Choose an answer before moving on, or flag this question to revisit it.</div>

            <div class="question-actions">
              <div class="action-group">
                <button id="previousButton" class="secondary" type="button">Previous</button>
                <button id="flagButton" class="ghost" type="button">Flag for review</button>
              </div>
              <button id="nextButton" class="primary" type="button">Next question</button>
            </div>
          </article>
        </div>

        <aside class="panel navigator">
          <h2>Question navigator</h2>
          <div id="navSummary" class="nav-summary"></div>
          <div id="questionGrid" class="question-grid"></div>
          <div class="legend">
            <div class="legend-row"><span class="dot dot-current"></span> Current</div>
            <div class="legend-row"><span class="dot dot-answered"></span> Answered</div>
            <div class="legend-row"><span class="dot dot-flagged"></span> Flagged</div>
          </div>
          <button id="submitButton" class="primary" type="button">Submit test</button>
          <button id="backFromQuizButton" class="secondary" type="button" style="width:100%; margin-top:10px;">Back to courses</button>
        </aside>
      </div>
    </section>

    <section id="resultsScreen" class="panel results-card hidden">
      <div class="score-hero">
        <div id="scoreRing" class="score-ring">
          <div class="score-ring-content">
            <strong id="scorePercent"></strong>
            <span id="scoreFraction"></span>
          </div>
        </div>
        <div>
          <div class="eyebrow">Assessment complete</div>
          <h2 id="resultTitle" class="result-title"></h2>
          <p id="resultCopy" class="result-copy"></p>
          <div id="resultSync" class="result-sync"></div>
        </div>
      </div>

      <div id="breakdown" class="breakdown"></div>
      <div class="result-actions">
        <button id="reviewWrongButton" class="primary" type="button">Review incorrect answers</button>
        <button id="reviewAllButton" class="secondary" type="button">Review all answers</button>
        <button id="printButton" class="secondary" type="button">Print results</button>
        <button id="retakeButton" class="ghost" type="button">Retake test</button>
        <button id="backFromResultsButton" class="secondary" type="button">Course library</button>
      </div>

      <h3 id="reviewTitle" class="review-title hidden">Answer review</h3>
      <div id="reviewList" class="review-list"></div>
    </section>
  </main>

  <div id="submitModal" class="modal-backdrop hidden" role="dialog" aria-modal="true" aria-labelledby="submitModalTitle">
    <div class="modal">
      <h2 id="submitModalTitle">Submit your test?</h2>
      <p id="submitModalCopy"></p>
      <div class="modal-actions">
        <button id="cancelSubmitButton" class="secondary" type="button">Continue test</button>
        <button id="confirmSubmitButton" class="danger" type="button">Submit and show marks</button>
      </div>
    </div>
  </div>

  <script>
    const COURSES = __COURSES_JSON__;
    const STORAGE_KEY = "rx27QuestionsBankV2";
    let activeCourse = COURSES["pharmacovigilance-pharmacoepidemiology"];
    let QUESTIONS = activeCourse.questions;

    const state = {
      courseId: activeCourse.id,
      candidate: "",
      current: 0,
      answers: {},
      flagged: {},
      attemptId: "",
      startedAt: "",
      submitted: false
    };

    const $ = (id) => document.getElementById(id);
    const portalScreen = $("portalScreen");
    const startScreen = $("startScreen");
    const quizScreen = $("quizScreen");
    const resultsScreen = $("resultsScreen");

    function saveState() {
      if (!state.submitted) {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
      }
    }

    function loadSavedState() {
      try {
        const saved = JSON.parse(localStorage.getItem(STORAGE_KEY));
        if (!saved || saved.submitted || !COURSES[saved.courseId]) return false;
        Object.assign(state, saved);
        activeCourse = COURSES[state.courseId];
        QUESTIONS = activeCourse.questions;
        return true;
      } catch {
        return false;
      }
    }

    function showScreen(screen) {
      [portalScreen, startScreen, quizScreen, resultsScreen].forEach((item) => item.classList.add("hidden"));
      screen.classList.remove("hidden");
      window.scrollTo({ top: 0, behavior: "instant" });
    }

    function returnToPortal() {
      $("submitModal").classList.add("hidden");
      if (!state.submitted && (state.current > 0 || answeredCount() > 0)) {
        $("resumeButton").classList.remove("hidden");
      }
      showScreen(portalScreen);
    }

    function setStartScreen() {
      $("startEyebrow").textContent = activeCourse.startEyebrow || "Interactive assessment";
      $("startTitle").textContent = activeCourse.title;
      $("startLead").textContent = activeCourse.startLead || "";
      $("featureGrid").innerHTML = "";
      (activeCourse.features || []).forEach((feature) => {
        const item = document.createElement("div");
        item.className = "feature";
        const value = document.createElement("strong");
        value.textContent = feature.value;
        const label = document.createElement("span");
        label.textContent = feature.label;
        item.append(value, label);
        $("featureGrid").appendChild(item);
      });
    }

    function openActiveCourse(courseId = "pharmacovigilance-pharmacoepidemiology") {
      if (!COURSES[courseId]) return;
      if (state.courseId !== courseId) {
        state.courseId = courseId;
        activeCourse = COURSES[courseId];
        QUESTIONS = activeCourse.questions;
        state.current = 0;
        state.answers = {};
        state.flagged = {};
        state.attemptId = "";
        state.startedAt = "";
        state.submitted = false;
      }
      setStartScreen();
      $("candidateName").value = state.candidate === "Candidate" ? "" : state.candidate;
      if (!state.submitted && (state.current > 0 || answeredCount() > 0)) {
        $("resumeButton").classList.remove("hidden");
      } else {
        $("resumeButton").classList.add("hidden");
      }
      showScreen(startScreen);
    }

    function isAnswered(question) {
      const answer = state.answers[question.number];
      if (question.type === "multiple_select") {
        return Array.isArray(answer) && answer.length > 0;
      }
      if (question.type === "short_answer" || question.type === "written_answer") {
        return typeof answer === "string" && answer.trim().length > 0;
      }
      return Boolean(answer);
    }

    function answeredCount() {
      return QUESTIONS.filter(isAnswered).length;
    }

    let progressSyncTimer;

    function createAttemptId() {
      if (globalThis.crypto?.randomUUID) {
        return globalThis.crypto.randomUUID();
      }
      const bytes = new Uint8Array(16);
      if (globalThis.crypto?.getRandomValues) {
        globalThis.crypto.getRandomValues(bytes);
      } else {
        for (let index = 0; index < bytes.length; index += 1) {
          bytes[index] = Math.floor(Math.random() * 256);
        }
      }
      bytes[6] = (bytes[6] & 0x0f) | 0x40;
      bytes[8] = (bytes[8] & 0x3f) | 0x80;
      const hex = Array.from(bytes, (byte) => byte.toString(16).padStart(2, "0"));
      return `${hex.slice(0, 4).join("")}-${hex.slice(4, 6).join("")}-${hex.slice(6, 8).join("")}-${hex.slice(8, 10).join("")}-${hex.slice(10).join("")}`;
    }

    function ensureAttemptIdentity() {
      state.courseId = activeCourse.id;
      if (!state.attemptId) state.attemptId = createAttemptId();
      if (!state.startedAt) state.startedAt = new Date().toISOString();
    }

    async function syncAttempt(action) {
      ensureAttemptIdentity();
      const payload = {
        action,
        attemptId: state.attemptId,
        candidate: state.candidate,
        courseId: activeCourse.id,
        startedAt: state.startedAt,
        answered: answeredCount(),
        currentQuestion: QUESTIONS[state.current]?.number || 1
      };
      if (action === "complete") payload.answers = state.answers;

      const response = await fetch("/api/attempt", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.error || "Progress could not be saved.");
      if (data.attemptId && data.attemptId !== state.attemptId) {
        state.attemptId = data.attemptId;
        saveState();
      }
      return data;
    }

    function scheduleProgressSync() {
      clearTimeout(progressSyncTimer);
      progressSyncTimer = setTimeout(() => {
        if (!state.submitted) syncAttempt("progress").catch(() => {});
      }, 900);
    }

    function extractNumbers(value) {
      return String(value)
        .replaceAll(",", "")
        .match(/-?\d+(?:\.\d+)?(?:e[+-]?\d+)?/gi)
        ?.map(Number)
        .filter(Number.isFinite) || [];
    }

    function numericAnswerIsCorrect(question, answer) {
      const expected = question.grading?.expectedNumbers || [];
      const numbers = extractNumbers(answer);
      const used = new Set();
      return expected.every((item) => {
        const index = numbers.findIndex((value, candidateIndex) =>
          !used.has(candidateIndex) && Math.abs(value - item.value) <= item.tolerance
        );
        if (index === -1) return false;
        used.add(index);
        return true;
      });
    }

    function answerIsCorrect(question, answer) {
      if (question.type === "multiple_select") {
        if (!Array.isArray(answer)) return false;
        return [...new Set(answer)].sort().join("") === [...question.answers].sort().join("");
      }
      if (question.type === "short_answer") {
        return numericAnswerIsCorrect(question, answer || "");
      }
      if (question.type === "written_answer") {
        return typeof answer === "string" && answer.trim().length >= (question.grading?.minLength || 1);
      }
      if (question.acceptedAnswers) {
        return question.acceptedAnswers.includes(answer);
      }
      return answer === question.answer;
    }

    function sectionOrder() {
      const sections = new Map();
      QUESTIONS.forEach((question) => {
        if (!sections.has(question.section)) {
          sections.set(question.section, question.sectionTitle);
        }
      });
      return [...sections.entries()].map(([key, title]) => ({ key, title }));
    }

    function renderNavigator() {
      const grid = $("questionGrid");
      grid.innerHTML = "";
      QUESTIONS.forEach((question, index) => {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "nav-number";
        button.textContent = question.number;
        button.setAttribute("aria-label", `Go to question ${question.number}`);
        if (index === state.current) button.classList.add("current");
        if (isAnswered(question)) button.classList.add("answered");
        if (state.flagged[question.number]) button.classList.add("flagged");
        button.addEventListener("click", () => {
          state.current = index;
          saveState();
          scheduleProgressSync();
          renderQuestion();
        });
        grid.appendChild(button);
      });
      $("navSummary").textContent = `${answeredCount()} answered - ${Object.keys(state.flagged).length} flagged`;
    }

    function renderQuestion() {
      const question = QUESTIONS[state.current];
      $("candidateDisplay").textContent = state.candidate || "Candidate";
      $("sectionDisplay").textContent = question.sectionTitle;
      $("progressDisplay").textContent = `Question ${question.number} of ${QUESTIONS.length}`;
      $("progressBar").style.width = `${((state.current + 1) / QUESTIONS.length) * 100}%`;
      $("questionSection").textContent = question.sectionTitle;
      $("questionNumber").textContent = `Question ${question.number}`;
      $("questionPrompt").textContent = question.prompt;
      $("unansweredNote").classList.add("hidden");

      const context = $("questionContext");
      context.innerHTML = "";
      const hasContext = question.context?.length || question.dataTable;
      context.classList.toggle("hidden", !hasContext);
      (question.context || []).forEach((line) => {
        const paragraph = document.createElement("p");
        paragraph.textContent = line;
        context.appendChild(paragraph);
      });
      if (question.dataTable) {
        const table = document.createElement("table");
        table.className = "data-table";
        const thead = document.createElement("thead");
        const headRow = document.createElement("tr");
        question.dataTable.headers.forEach((heading) => {
          const cell = document.createElement("th");
          cell.textContent = heading;
          headRow.appendChild(cell);
        });
        thead.appendChild(headRow);
        const tbody = document.createElement("tbody");
        question.dataTable.rows.forEach((row) => {
          const tr = document.createElement("tr");
          row.forEach((value) => {
            const cell = document.createElement("td");
            cell.textContent = value;
            tr.appendChild(cell);
          });
          tbody.appendChild(tr);
        });
        table.append(thead, tbody);
        context.appendChild(table);
      }

      const statements = $("statementList");
      statements.innerHTML = "";
      if (question.statements) {
        question.statements.forEach((statement) => {
          const row = document.createElement("div");
          row.className = "statement";
          const number = document.createElement("strong");
          number.textContent = `${statement.number}.`;
          const text = document.createElement("span");
          text.textContent = statement.text;
          row.append(number, text);
          statements.appendChild(row);
        });
        statements.classList.remove("hidden");
      } else {
        statements.classList.add("hidden");
      }

      const choices = $("choices");
      choices.innerHTML = "";
      (question.choices || []).forEach((choice) => {
        const label = document.createElement("label");
        label.className = "choice";
        const selected = question.type === "multiple_select"
          ? Array.isArray(state.answers[question.number]) && state.answers[question.number].includes(choice.key)
          : state.answers[question.number] === choice.key;
        if (selected) label.classList.add("selected");

        const input = document.createElement("input");
        input.type = question.type === "multiple_select" ? "checkbox" : "radio";
        input.name = `question-${question.number}`;
        input.value = choice.key;
        input.checked = selected;
        input.addEventListener("change", () => {
          if (question.type === "multiple_select") {
            const next = new Set(Array.isArray(state.answers[question.number]) ? state.answers[question.number] : []);
            if (input.checked) next.add(choice.key);
            else next.delete(choice.key);
            state.answers[question.number] = [...next].sort();
          } else {
            state.answers[question.number] = choice.key;
          }
          delete state.flagged[question.number];
          saveState();
          scheduleProgressSync();
          renderQuestion();
        });

        const key = document.createElement("span");
        key.className = "choice-key";
        key.textContent = choice.key;
        const text = document.createElement("span");
        text.textContent = choice.text;
        label.append(input, key, text);
        choices.appendChild(label);
      });

      const shortAnswerArea = $("shortAnswerArea");
      const shortAnswerInput = $("shortAnswerInput");
      const needsText = question.type === "short_answer" || question.type === "written_answer";
      shortAnswerArea.classList.toggle("hidden", !needsText);
      if (needsText) {
        shortAnswerInput.value = state.answers[question.number] || "";
        shortAnswerInput.oninput = () => {
          state.answers[question.number] = shortAnswerInput.value;
          delete state.flagged[question.number];
          saveState();
          scheduleProgressSync();
          renderNavigator();
        };
      } else {
        shortAnswerInput.value = "";
        shortAnswerInput.oninput = null;
      }

      $("previousButton").disabled = state.current === 0;
      $("nextButton").textContent = state.current === QUESTIONS.length - 1 ? "Review and submit" : "Next question";
      $("flagButton").textContent = state.flagged[question.number] ? "Remove flag" : "Flag for review";
      renderNavigator();
    }

    function goNext() {
      const question = QUESTIONS[state.current];
      if (!isAnswered(question) && !state.flagged[question.number]) {
        $("unansweredNote").classList.remove("hidden");
        return;
      }
      if (state.current < QUESTIONS.length - 1) {
        state.current += 1;
        saveState();
        scheduleProgressSync();
        renderQuestion();
        window.scrollTo({ top: 0, behavior: "smooth" });
      } else {
        openSubmitModal();
      }
    }

    function openSubmitModal() {
      const unanswered = QUESTIONS.length - answeredCount();
      const flagged = Object.keys(state.flagged).length;
      const parts = [];
      parts.push(unanswered ? `${unanswered} question${unanswered === 1 ? "" : "s"} unanswered` : "All questions answered");
      if (flagged) parts.push(`${flagged} flagged for review`);
      $("submitModalCopy").textContent = `${parts.join(" and ")}. Once submitted, your marks and answer review will be displayed.`;
      $("submitModal").classList.remove("hidden");
    }

    function calculateResults() {
      const sectionTotals = {};
      const sectionCorrect = {};
      let correct = 0;
      QUESTIONS.forEach((question) => {
        sectionTotals[question.section] = (sectionTotals[question.section] || 0) + 1;
        sectionCorrect[question.section] = sectionCorrect[question.section] || 0;
        if (answerIsCorrect(question, state.answers[question.number])) {
          correct += 1;
          sectionCorrect[question.section] += 1;
        }
      });
      return { correct, sectionTotals, sectionCorrect, percent: Math.round((correct / QUESTIONS.length) * 100) };
    }

    function submitTest() {
      clearTimeout(progressSyncTimer);
      state.submitted = true;
      localStorage.removeItem(STORAGE_KEY);
      $("submitModal").classList.add("hidden");
      const results = calculateResults();
      $("scorePercent").textContent = `${results.percent}%`;
      $("scoreFraction").textContent = `${results.correct} / ${QUESTIONS.length} marks`;
      $("scoreRing").style.setProperty("--score-angle", `${results.percent * 3.6}deg`);
      $("resultTitle").textContent = `${state.candidate || "Candidate"}, your score is ${results.correct} out of ${QUESTIONS.length}.`;
      $("resultCopy").textContent =
        results.percent >= 80 ? "Excellent performance. Review the few missed items to consolidate your understanding." :
        results.percent >= 60 ? "Good work. Use the answer review to focus on the topics that need reinforcement." :
        results.percent >= 50 ? "You have a workable foundation. A targeted review of the missed questions will help." :
        "Use the detailed answer review as a study guide, then retake the assessment when ready.";

      $("breakdown").innerHTML = "";
      sectionOrder().forEach(({ key, title }) => {
        const card = document.createElement("div");
        card.className = "breakdown-card";
        const label = document.createElement("span");
        label.textContent = title;
        const score = document.createElement("strong");
        score.textContent = `${results.sectionCorrect[key] || 0} / ${results.sectionTotals[key]}`;
        card.append(label, score);
        $("breakdown").appendChild(card);
      });

      $("reviewList").innerHTML = "";
      $("reviewTitle").classList.add("hidden");
      $("resultSync").textContent = "Saving this result to the private instructor dashboard...";
      showScreen(resultsScreen);

      syncAttempt("complete")
        .then((serverResult) => {
          $("resultSync").textContent =
            `Result saved privately: ${serverResult.score}/${QUESTIONS.length} (${serverResult.percentage}%).`;
        })
        .catch(() => {
          $("resultSync").textContent =
            "Your marks are shown here, but this result could not be sent to the instructor dashboard.";
        });
    }

    function answerText(question, answer) {
      if (question.type === "multiple_select") {
        if (!Array.isArray(answer) || answer.length === 0) return "No answer selected";
        return answer.map((key) => {
          const choice = question.choices.find((item) => item.key === key);
          return choice ? `${key}. ${choice.text}` : key;
        }).join("; ");
      }
      if (question.type === "short_answer" || question.type === "written_answer") {
        return answer?.trim() || "No answer selected";
      }
      if (!answer) return "No answer selected";
      const choice = question.choices?.find((item) => item.key === answer);
      return choice ? `${answer}. ${choice.text}` : answer;
    }

    function correctText(question) {
      if (question.expected) return question.expected;
      if (question.type === "multiple_select") return answerText(question, question.answers);
      return answerText(question, question.answer);
    }

    function renderReview(mode) {
      const list = $("reviewList");
      list.innerHTML = "";
      const visible = QUESTIONS.filter((question) => {
        const correct = answerIsCorrect(question, state.answers[question.number]);
        return mode === "all" || !correct;
      });

      visible.forEach((question) => {
        const isCorrect = answerIsCorrect(question, state.answers[question.number]);
        const item = document.createElement("article");
        item.className = `review-item ${isCorrect ? "correct" : "wrong"}`;

        const head = document.createElement("div");
        head.className = "review-head";
        const title = document.createElement("strong");
        title.textContent = `Question ${question.number} · Section ${question.section}`;
        const status = document.createElement("span");
        status.className = "review-status";
        status.textContent = isCorrect ? "Correct" : "Incorrect";
        head.append(title, status);

        const prompt = document.createElement("p");
        prompt.className = "review-prompt";
        prompt.textContent = question.prompt;

        const selected = document.createElement("div");
        selected.className = "review-answer";
        selected.innerHTML = `<b>Your answer:</b> ${escapeHtml(answerText(question, state.answers[question.number]))}`;

        const correctAnswer = document.createElement("div");
        correctAnswer.className = "review-answer";
        correctAnswer.innerHTML = `<b>Correct answer:</b> ${escapeHtml(correctText(question))}`;

        item.append(head, prompt, selected, correctAnswer);
        list.appendChild(item);
      });

      $("reviewTitle").textContent = mode === "all" ? "Review all answers" : "Review incorrect answers";
      $("reviewTitle").classList.remove("hidden");
      $("reviewTitle").scrollIntoView({ behavior: "smooth", block: "start" });
    }

    function escapeHtml(value) {
      return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
    }

    function beginTest(resume = false) {
      if (!resume) {
        const candidate = $("candidateName").value.trim();
        if (!candidate) {
          $("candidateName").setCustomValidity("Enter your name before starting the test.");
          $("candidateName").reportValidity();
          $("candidateName").focus();
          return;
        }
        $("candidateName").setCustomValidity("");
        state.courseId = activeCourse.id;
        state.candidate = candidate;
        state.current = 0;
        state.answers = {};
        state.flagged = {};
        state.attemptId = createAttemptId();
        state.startedAt = new Date().toISOString();
        state.submitted = false;
      } else {
        ensureAttemptIdentity();
      }
      saveState();
      showScreen(quizScreen);
      renderQuestion();
      syncAttempt(resume ? "progress" : "start").catch(() => {});
    }

    $("openPharmacovigilanceButton").addEventListener("click", () => openActiveCourse("pharmacovigilance-pharmacoepidemiology"));
    $("openPharmacoeconomicsButton").addEventListener("click", () => openActiveCourse("pharmacoeconomics"));
    $("openClinicalPkButton").addEventListener("click", () => openActiveCourse("clinical-pharmacokinetics-pharmacogenomics"));
    $("backFromStartButton").addEventListener("click", returnToPortal);
    $("backFromQuizButton").addEventListener("click", returnToPortal);
    $("backFromResultsButton").addEventListener("click", returnToPortal);
    $("startButton").addEventListener("click", () => beginTest(false));
    $("resumeButton").addEventListener("click", () => beginTest(true));
    $("previousButton").addEventListener("click", () => {
      if (state.current > 0) {
        state.current -= 1;
        saveState();
        scheduleProgressSync();
        renderQuestion();
      }
    });
    $("nextButton").addEventListener("click", goNext);
    $("flagButton").addEventListener("click", () => {
      const number = QUESTIONS[state.current].number;
      if (state.flagged[number]) delete state.flagged[number];
      else state.flagged[number] = true;
      saveState();
      scheduleProgressSync();
      renderQuestion();
    });
    $("submitButton").addEventListener("click", openSubmitModal);
    $("cancelSubmitButton").addEventListener("click", () => $("submitModal").classList.add("hidden"));
    $("confirmSubmitButton").addEventListener("click", submitTest);
    $("reviewWrongButton").addEventListener("click", () => renderReview("wrong"));
    $("reviewAllButton").addEventListener("click", () => renderReview("all"));
    $("printButton").addEventListener("click", () => window.print());
    $("retakeButton").addEventListener("click", () => {
      state.current = 0;
      state.answers = {};
      state.flagged = {};
      state.attemptId = "";
      state.startedAt = "";
      state.submitted = false;
      $("candidateName").value = state.candidate === "Candidate" ? "" : state.candidate;
      setStartScreen();
      showScreen(startScreen);
    });

    if (loadSavedState()) {
      setStartScreen();
      $("candidateName").value = state.candidate === "Candidate" ? "" : state.candidate;
      $("resumeButton").classList.remove("hidden");
    }
  </script>
</body>
</html>
"""


def build():
    model = json.loads(SOURCE_MODEL.read_text(encoding="utf-8"))
    questions = parse_questions(model)
    courses = load_courses(questions)
    courses_json = json.dumps(courses, ensure_ascii=False).replace("</", "<\\/")
    output = HTML_TEMPLATE.replace("__COURSES_JSON__", courses_json)
    OUTPUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_HTML.write_text(output, encoding="utf-8")
    for extra_output in EXTRA_OUTPUT_HTML:
        extra_output.parent.mkdir(parents=True, exist_ok=True)
        extra_output.write_text(output, encoding="utf-8")
    COURSE_DATA_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    COURSE_DATA_OUTPUT.write_text(
        f"export const COURSES = {courses_json};\n",
        encoding="utf-8",
    )

    summary = {
        "outputs": [
            str(path.resolve()) for path in (OUTPUT_HTML, *EXTRA_OUTPUT_HTML, COURSE_DATA_OUTPUT)
        ],
        "courses": {
            course_id: {
                "questions": len(course.get("questions", [])),
                "sections": section_counts(course.get("questions", [])),
            }
            for course_id, course in courses.items()
            if course.get("questions")
        },
        "questions": len(questions),
        "sections": {
            section: sum(1 for question in questions if question["section"] == section)
            for section in ("A", "B", "C")
        },
        "answers": len({question["number"]: question["answer"] for question in questions}),
        "q95_choices": questions[94]["statements"],
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        build()
    except Exception as error:
        print(f"Build failed: {error}", file=sys.stderr)
        raise
