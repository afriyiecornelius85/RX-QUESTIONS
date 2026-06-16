import json
import re
from pathlib import Path

from docx import Document


WORKED_ANSWERS = Path(r"C:\Users\USER\Downloads\Pharmacoeconomics_Answers.docx")
QUESTION_BANK = Path(r"C:\Users\USER\Downloads\PHM507_100_Questions_v2.docx")
OUTPUT = Path("pharmacoeconomics-course.json")


def clean_text(value):
    return re.sub(r"\s+", " ", value.replace("\u2713", "")).strip()


def paragraphs(path):
    document = Document(path)
    return [text for text in (paragraph.text.strip() for paragraph in document.paragraphs) if text]


def parse_worked_answers(path):
    texts = paragraphs(path)
    questions = []
    index = 0

    while index < len(texts):
        match = re.match(r"^(\d{1,3})\.\s+(.*)", texts[index], re.S)
        if not match:
            index += 1
            continue

        original_number = int(match.group(1))
        if not 1 <= original_number <= 40:
            index += 1
            continue

        prompt = clean_text(match.group(2))
        choices = []
        answer = None
        working_lines = []
        index += 1

        while index < len(texts):
            next_question = re.match(r"^(\d{1,3})\.\s+", texts[index])
            if next_question and 1 <= int(next_question.group(1)) <= 40:
                break

            option_match = re.match(r"^([A-E])\.\s+(.*)", texts[index], re.S)
            answer_match = re.match(r"^Answer:\s*([A-E])", texts[index], re.I)
            if option_match:
                key = option_match.group(1)
                text = clean_text(option_match.group(2))
                if "\u2713" in texts[index]:
                    answer = key
                choices.append({"key": key, "text": text})
            elif answer_match:
                answer = answer_match.group(1).upper()
            elif texts[index].startswith("Working:"):
                working_lines.append(clean_text(texts[index]))

            index += 1

        if not choices or not answer:
            raise ValueError(f"Could not parse worked-answer question {original_number}.")

        answer_choice = next(choice["text"] for choice in choices if choice["key"] == answer)
        expected = f"Answer: {answer}. {answer_choice}"
        if working_lines:
            expected = f"{expected}\n" + "\n".join(working_lines)

        questions.append(
            {
                "section": "CORE",
                "sectionTitle": "Core Pharmacoeconomics",
                "type": "multiple_choice",
                "prompt": prompt,
                "choices": choices,
                "answer": answer,
                "expected": expected,
                "source": "Pharmacoeconomics_Answers.docx",
                "sourceQuestionNumber": original_number,
            }
        )

    if len(questions) != 40:
        raise ValueError(f"Expected 40 worked-answer questions, found {len(questions)}.")
    return questions


def parse_answer_key(texts):
    try:
        start = texts.index("ANSWER KEY")
    except ValueError as exc:
        raise ValueError("Could not find ANSWER KEY in question bank.") from exc

    answers = {}
    explanations = {}
    for text in texts[start + 1 :]:
        match = re.match(r"^(\d{1,3})\.\s+([A-Ea-e])(?:\s*[\u2014\u2013-]\s*(.*))?$", text, re.S)
        if match:
            number = int(match.group(1))
            answers[number] = match.group(2).upper()
            if match.group(3):
                explanations[number] = clean_text(match.group(3))

    if sorted(answers) != list(range(1, 101)):
        raise ValueError("Could not parse a complete 1-100 answer key.")
    return answers, explanations


def split_multiple_completion_prompt(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        return clean_text(text), []

    prompt = clean_text(lines[0])
    statements = []
    for line in lines[1:]:
        match = re.match(r"^(I{1,3}|IV|V)\.\s+(.*)", line)
        if match:
            statements.append({"number": match.group(1), "text": clean_text(match.group(2))})
    return prompt, statements


def parse_question_bank(path):
    texts = paragraphs(path)
    answers, explanations = parse_answer_key(texts)
    questions = []
    index = 0

    while index < len(texts):
        if texts[index] == "ANSWER KEY":
            break

        match = re.match(r"^(\d{1,3})\.\s+(.*)", texts[index], re.S)
        if not match:
            index += 1
            continue

        original_number = int(match.group(1))
        if not 1 <= original_number <= 100:
            index += 1
            continue

        raw_prompt = match.group(2).strip()
        choices = []
        index += 1
        while index < len(texts):
            if texts[index] == "ANSWER KEY":
                break
            if re.match(r"^(\d{1,3})\.\s+", texts[index]):
                break
            option_match = re.match(r"^([A-Ea-e])\.\s+(.*)", texts[index], re.S)
            if option_match:
                choices.append(
                    {
                        "key": option_match.group(1).upper(),
                        "text": clean_text(option_match.group(2)),
                    }
                )
            index += 1

        if len(choices) != 5:
            raise ValueError(f"Question bank item {original_number} did not have five choices.")

        if original_number <= 20:
            section = "AR"
            section_title = "Assertion & Reason"
            question_type = "assertion_reason"
            prompt = clean_text(raw_prompt)
            statements = None
        elif original_number <= 50:
            section = "MCQ"
            section_title = "Multiple Choice"
            question_type = "multiple_choice"
            prompt = clean_text(raw_prompt)
            statements = None
        else:
            section = "MC"
            section_title = "Multiple Completion"
            question_type = "multiple_completion"
            prompt, statements = split_multiple_completion_prompt(raw_prompt)

        answer = answers[original_number]
        expected = f"Answer: {answer}"
        if explanations.get(original_number):
            expected = f"{expected}. {explanations[original_number]}"

        question = {
            "section": section,
            "sectionTitle": section_title,
            "type": question_type,
            "prompt": prompt,
            "choices": choices,
            "answer": answer,
            "expected": expected,
            "source": "PHM507_100_Questions_v2.docx",
            "sourceQuestionNumber": original_number,
        }
        if statements:
            question["statements"] = statements
        questions.append(question)

    if len(questions) != 100:
        raise ValueError(f"Expected 100 bank questions, found {len(questions)}.")
    return questions


def evenly_spaced_sample(items, count):
    if count > len(items):
        raise ValueError("Cannot sample more items than are available.")
    if count == len(items):
        return list(items)
    if count == 1:
        return [items[0]]
    indexes = [round(position * (len(items) - 1) / (count - 1)) for position in range(count)]
    return [items[index] for index in indexes]


def build_course():
    core_questions = parse_worked_answers(WORKED_ANSWERS)
    bank_questions = parse_question_bank(QUESTION_BANK)
    sampled = (
        evenly_spaced_sample([q for q in bank_questions if q["section"] == "AR"], 6)
        + evenly_spaced_sample([q for q in bank_questions if q["section"] == "MCQ"], 9)
        + evenly_spaced_sample([q for q in bank_questions if q["section"] == "MC"], 15)
    )

    questions = core_questions + sampled
    for number, question in enumerate(questions, start=1):
        question["number"] = number

    course = {
        "id": "pharmacoeconomics",
        "title": "Pharmacoeconomics",
        "shortTitle": "Pharmacoeconomics",
        "icon": "PE",
        "statusLabel": f"{len(questions)} questions",
        "description": "Core worked pharmacoeconomics questions plus a representative sampled objective set.",
        "startEyebrow": "Interactive pharmacoeconomics assessment",
        "startLead": "Answer core pharmacoeconomics and sampled PHM507 objective questions. Your score is calculated after submission.",
        "features": [
            {"value": "40", "label": "worked-answer questions"},
            {"value": "6", "label": "Assertion & Reason sample"},
            {"value": "9", "label": "single-best-answer sample"},
            {"value": "15", "label": "multiple-completion sample"},
        ],
        "questions": questions,
        "sampledSourceQuestionNumbers": [question["sourceQuestionNumber"] for question in sampled],
    }
    OUTPUT.write_text(json.dumps(course, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return course


if __name__ == "__main__":
    course = build_course()
    summary = {
        "output": str(OUTPUT.resolve()),
        "questions": len(course["questions"]),
        "sampledSourceQuestionNumbers": course["sampledSourceQuestionNumbers"],
    }
    print(json.dumps(summary, indent=2))
