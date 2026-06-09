from dotenv import load_dotenv
import os
from openai import OpenAI
from .read_file import read_file
from .history import add_history_record, show_history
from .evaluator import evaluate_answers


MODES = {
    "short": """
Summarize the following text in a short and clear way.
Keep the answer concise, direct, and easy to understand.
Do not add unnecessary details.
""",

    "bullet": """
Summarize the following text into clear bullet points.
Make the bullet points clean, readable, and focused on the main ideas.
Do not write long paragraphs.
""",

    "insights": """
Extract the key insights and most important takeaways from the following text.
Focus on what matters most, what can be learned, and what conclusions can be drawn.
Write in a clear and structured way.
""",

    "study": """
Act as an expert study assistant.

Explain the content clearly for a student using:
- simple language
- logical structure
- sections with clear titles

Always include:
1. What is the topic?
2. The main ideas
3. How it works or how to understand it
4. Real-world examples if applicable
5. Key challenges, limitations, or important notes
6. Why this topic matters

Do not just summarize.
Focus on helping the student understand the content deeply.
Avoid repetition.
""",

    "quiz": """
Act as a teacher.

Generate exactly 5 questions based on the content:
- 3 multiple choice questions (MCQ)
- 2 short-answer questions

Formatting rules:
- Number each question clearly like this: 1. 2. 3. 4. 5.
- Put each question on separate lines
- For MCQ, include options A, B, C, D
- Do not provide answers
- Keep the format neat and consistent
""",

    "ask": """
Answer the user's question based only on the provided text.
Do not use outside knowledge.
If the answer is not found in the text, clearly say:
'The answer is not available in the provided text.'
Be accurate, clear, and concise.
"""
}

def parse_quiz_questions(questions_text):
    lines = questions_text.splitlines()
    questions = []
    current_question = []

    for line in lines:
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith("1.") or stripped.startswith("2.") or stripped.startswith("3.") or stripped.startswith("4.") or stripped.startswith("5."):
            if current_question:
                questions.append("\n".join(current_question))
                current_question = []

        current_question.append(line)

    if current_question:
        questions.append("\n".join(current_question))

    return questions

def ask_questions_interactively(questions_list):
    answers = []

    print("\n--- Answer the questions one by one ---\n")

    for i, question in enumerate(questions_list, start=1):
        print(f"\nQuestion {i}:")
        print(question)
        answer = input("\nYour answer >> ").strip()
        answers.append(f"Question {i} Answer: {answer}")

    return "\n".join(answers)



def clean_text(text):
    text = text.replace("\n", " ")
    text = " ".join(text.split())
    return text


def split_text(text, chunk_size=200, overlap=50):
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap

    return chunks


def summarize_chunk(client, mode, content):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": MODES[mode]
            },
            {
                "role": "user",
                "content": content
            }
        ]
    )

    return response.choices[0].message.content


def get_user_input():
    print("\nChoose input type: text / file")
    input_type = input("Type >> ").strip().lower()

    if input_type == "text":
        print("\nEnter your text:\n")
        user_input = input(">> ").strip()

        if not user_input:
            print("Text cannot be empty")
            return None, None, None

        return clean_text(user_input), "text", None

    elif input_type == "file":
        file_path = input("Enter file path >> ").strip()

        if not file_path:
            print("File path cannot be empty")
            return None, None, None

        user_input = read_file(file_path)

        if not user_input:
            return None, None, None

        user_input = clean_text(user_input)

        print("\n--- DEBUG ---")
        print(f"Text length: {len(user_input)}")
        print(user_input[:500])
        print("--------------\n")

        return user_input, "file", file_path

    else:
        print("Invalid input type")
        return None, None, None


def handle_ask_mode(client, text, question):
    chunks = split_text(text, chunk_size=200, overlap=50)
    partial_answers = []

    print(f"\nNumber of chunks: {len(chunks)}")

    for i, chunk in enumerate(chunks, start=1):
        print(f"Processing chunk {i}/{len(chunks)}...")
        prompt = f"Context:\n{chunk}\n\nQuestion:\n{question}"
        answer = summarize_chunk(client, "ask", prompt)
        partial_answers.append(answer)

    combined_text = " ".join(partial_answers)

    print("Generating final answer...")
    final_prompt = f"Context:\n{combined_text}\n\nQuestion:\n{question}"
    final_answer = summarize_chunk(client, "ask", final_prompt)

    print("\n--- Final Answer ---")
    print(final_answer)
    print()

    return final_answer


def handle_other_modes(client, mode, text):
    chunks = split_text(text, chunk_size=200, overlap=50)
    partial_outputs = []

    print(f"\nNumber of chunks: {len(chunks)}")

    for i, chunk in enumerate(chunks, start=1):
        print(f"Summarizing chunk {i}/{len(chunks)}...")
        output = summarize_chunk(client, mode, chunk)
        partial_outputs.append(output)

    combined_text = " ".join(partial_outputs)

    print("Generating final output...")
    final_output = summarize_chunk(client, mode, combined_text)

    print("\n--- Final Output ---")
    print(final_output)
    print()

    return final_output


def main():
    load_dotenv()

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        print("GROQ_API_KEY not found in .env file")
        return

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1"
    )

    print("AI Study Assistant is running.")

    while True:
        print("\nChoose mode: short / bullet / insights / study / quiz / ask / history (or type 'exit')")
        mode = input("Mode >> ").strip().lower()

        if mode == "exit":
            print("Goodbye!")
            break

        if mode == "history":
            show_history(limit=10)
            continue

        if mode not in MODES:
            print("Invalid mode")
            continue

        user_input, input_type, file_path = get_user_input()

        if not user_input:
            continue

        try:
            if mode == "ask":
                question = input("\nEnter your question >> ").strip()

                if not question:
                    print("Question cannot be empty")
                    continue

                final_output = handle_ask_mode(client, user_input, question)

                add_history_record(
                    mode=mode,
                    input_type=input_type,
                    user_input=user_input,
                    output=final_output,
                    question=question,
                    file_path=file_path
                )


            elif mode == "quiz":

                questions = handle_other_modes(client, mode, user_input)

                questions_list = parse_quiz_questions(questions)

                if not questions_list:
                    print("Could not parse quiz questions.")

                    continue

                user_answers = ask_questions_interactively(questions_list)

                if not user_answers.strip():
                    print("Answers cannot be empty")

                    continue

                evaluation = evaluate_answers(client, questions, user_answers)

                print("\n--- Evaluation ---")

                print(evaluation)

                print()

                add_history_record(

                    mode=mode,

                    input_type=input_type,

                    user_input=user_input,

                    output=evaluation,

                    file_path=file_path

                )

            else:
                final_output = handle_other_modes(client, mode, user_input)

                add_history_record(
                    mode=mode,
                    input_type=input_type,
                    user_input=user_input,
                    output=final_output,
                    file_path=file_path
                )

        except Exception as e:
            print(f"Error while processing: {e}")


if __name__ == "__main__":
    main()