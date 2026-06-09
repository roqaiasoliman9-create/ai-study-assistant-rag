import json
import os
from datetime import datetime


HISTORY_FILE = "data/history.json"


def ensure_history_file():
    os.makedirs("data", exist_ok=True)

    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "w", encoding="utf-8") as file:
            json.dump([], file, ensure_ascii=False, indent=4)


def load_history():
    ensure_history_file()

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError:
        return []


def save_history(history):
    ensure_history_file()

    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, ensure_ascii=False, indent=4)


def add_history_record(mode, input_type, user_input, output, question=None, file_path=None):
    history = load_history()

    record = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "mode": mode,
        "input_type": input_type,
        "file_path": file_path,
        "question": question,
        "input_preview": user_input[:500],
        "output": output
    }

    history.append(record)
    save_history(history)


def show_history(limit=5):
    history = load_history()

    if not history:
        print("No history found.")
        return

    print("\n--- History ---\n")

    for i, record in enumerate(history[-limit:], start=1):
        print(f"Record #{i}")
        print(f"Time: {record['timestamp']}")
        print(f"Mode: {record['mode']}")
        print(f"Input type: {record['input_type']}")

        if record.get("file_path"):
            print(f"File: {record['file_path']}")

        if record.get("question"):
            print(f"Question: {record['question']}")

        print(f"Input preview: {record['input_preview'][:200]}")
        print(f"Output preview: {record['output'][:300]}")
        print("-" * 40)