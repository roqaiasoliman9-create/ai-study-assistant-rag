import re


def parse_flashcards(flashcards_text: str) -> list[dict]:
    cards = []
    blocks = re.split(r"Flashcard\s+\d+", flashcards_text)

    for block in blocks:
        block = block.strip()
        if not block:
            continue

        front_match = re.search(r"Front:\s*(.+)", block)
        back_match = re.search(r"Back:\s*(.+)", block, re.DOTALL)

        if front_match and back_match:
            front = front_match.group(1).strip()
            back = back_match.group(1).strip()

            cards.append({
                "front": front,
                "back": back
            })

    return cards