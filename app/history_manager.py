import json
import os
from datetime import datetime


BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
HISTORY_FILE = os.path.join(DATA_DIR, "quiz_history.json")


def ensure_history_file():
    os.makedirs(DATA_DIR, exist_ok=True)

    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "w", encoding="utf-8") as file:
            json.dump([], file, ensure_ascii=False, indent=4)


def load_quiz_history():
    ensure_history_file()

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError:
        return []


def save_quiz_history(history):
    ensure_history_file()

    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, ensure_ascii=False, indent=4)


def extract_score(evaluation_text: str) -> str:
    lines = evaluation_text.splitlines()

    for line in lines:
        if "Score:" in line:
            return line.replace("**", "").strip()

    return "Score: Not found"


def add_quiz_attempt(source_text, questions, user_answers, evaluation):
    history = load_quiz_history()

    record = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "score": extract_score(evaluation),
        "questions": questions,
        "user_answers": user_answers,
        "evaluation": evaluation,
        "source_preview": source_text[:500]
    }

    history.append(record)
    save_quiz_history(history)

def get_recent_attempts(limit=5):
    history = load_quiz_history()
    return history[-limit:][::-1]

def get_quiz_stats():
    history = load_quiz_history()

    if not history:
        return {
            "total_attempts": 0,
            "latest_score": "N/A",
            "best_score": "N/A"
        }

    scores = []

    for item in history:
        score_text = item.get("score", "")
        if "/" in score_text:
            try:
                value = score_text.split(":")[-1].strip()
                numeric = int(value.split("/")[0])
                scores.append(numeric)
            except Exception:
                pass

    latest_score = history[-1].get("score", "N/A")
    best_score = f"Score: {max(scores)}/10" if scores else "N/A"

    return {
        "total_attempts": len(history),
        "latest_score": latest_score,
        "best_score": best_score
    }