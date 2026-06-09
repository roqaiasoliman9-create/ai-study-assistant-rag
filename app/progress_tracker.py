import json
import os
import re
from datetime import datetime


BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
WEAK_TOPICS_FILE = os.path.join(DATA_DIR, "weak_topics.json")


def ensure_weak_topics_file():
    os.makedirs(DATA_DIR, exist_ok=True)

    if not os.path.exists(WEAK_TOPICS_FILE):
        with open(WEAK_TOPICS_FILE, "w", encoding="utf-8") as file:
            json.dump([], file, ensure_ascii=False, indent=4)


def load_weak_topics():
    ensure_weak_topics_file()

    try:
        with open(WEAK_TOPICS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError:
        return []


def save_weak_topics(records):
    ensure_weak_topics_file()

    with open(WEAK_TOPICS_FILE, "w", encoding="utf-8") as file:
        json.dump(records, file, ensure_ascii=False, indent=4)


def extract_incorrect_questions(evaluation_text: str) -> list[dict]:
    lines = evaluation_text.splitlines()
    incorrect_items = []

    current_question = None
    current_text = []

    for line in lines:
        stripped = line.strip()

        if re.match(r"^\d+\.", stripped):
            if current_question and current_text:
                block_text = " ".join(current_text)
                if "Incorrect" in block_text:
                    incorrect_items.append({
                        "question_number": current_question,
                        "details": block_text
                    })

            current_question = stripped.split(".")[0]
            current_text = [stripped]
        else:
            if current_question:
                current_text.append(stripped)

    if current_question and current_text:
        block_text = " ".join(current_text)
        if "Incorrect" in block_text:
            incorrect_items.append({
                "question_number": current_question,
                "details": block_text
            })

    return incorrect_items


def add_weak_topics_record(evaluation_text: str):
    records = load_weak_topics()
    incorrect_items = extract_incorrect_questions(evaluation_text)

    if not incorrect_items:
        return

    record = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "incorrect_items": incorrect_items
    }

    records.append(record)
    save_weak_topics(records)


def get_recent_weak_topics(limit=10):
    records = load_weak_topics()
    return records[-limit:][::-1]

def get_weak_topics_summary():
    records = load_weak_topics()

    total_attempts_with_errors = len(records)
    total_incorrect_questions = sum(len(record["incorrect_items"]) for record in records)

    latest_items = []
    if records:
        latest_items = records[-1]["incorrect_items"]

    return {
        "total_attempts_with_errors": total_attempts_with_errors,
        "total_incorrect_questions": total_incorrect_questions,
        "latest_items": latest_items
    }