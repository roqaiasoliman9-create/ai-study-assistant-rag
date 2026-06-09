import re


def parse_quiz_questions(questions_text: str) -> list[dict]:
    lines = questions_text.splitlines()
    questions = []
    current_question = []

    for line in lines:
        stripped = line.strip()

        if not stripped:
            continue

        if re.match(r"^\d+\.", stripped):
            if current_question:
                questions.append(_build_question_object(current_question))
                current_question = []

        current_question.append(stripped)

    if current_question:
        questions.append(_build_question_object(current_question))

    return questions


def _build_question_object(question_lines: list[str]) -> dict:
    question_text = question_lines[0]
    options = []

    for line in question_lines[1:]:
        if re.match(r"^[-•]?\s*[A-D]\)", line) or re.match(r"^[A-D]\)", line):
            clean_option = line.lstrip("-• ").strip()
            options.append(clean_option)

    question_type = "mcq" if options else "short"

    return {
        "question": question_text,
        "type": question_type,
        "options": options
    }