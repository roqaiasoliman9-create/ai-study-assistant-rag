import os
from openai import OpenAI
from dotenv import load_dotenv


load_dotenv()


# =========================================================
# GROQ / OPENAI-COMPATIBLE CLIENT
# =========================================================
def get_client() -> OpenAI:
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is missing. Please add it to your .env file."
        )

    return OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
    )


# =========================================================
# PROMPT MODES
# =========================================================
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
- 3 multiple choice questions
- 2 short-answer questions

Formatting rules:
- Number each question exactly like: 1. 2. 3. 4. 5.
- For each MCQ, provide exactly 4 options:
  A) ...
  B) ...
  C) ...
  D) ...
- Put each question and its options on separate lines
- Do not provide answers
- Keep the formatting consistent and clean.
""",

    "ask": """
Answer the user's question based only on the provided text.
Do not use outside knowledge.
If the answer is not found in the text, clearly say:
'The answer is not available in the provided text.'
Be accurate, clear, and concise.
""",

    "flashcards": """
Act as a study assistant.

Generate concise flashcards from the content.

Rules:
- Create 5 to 10 flashcards
- Each flashcard must have:
  Front: a short question or concept
  Back: a short clear answer or definition
- Keep them useful for revision
- Do not make them too long
- Use this exact format:

Flashcard 1
Front: ...
Back: ...

Flashcard 2
Front: ...
Back: ...
"""
}


# =========================================================
# BASIC TEXT HELPERS
# =========================================================
def clean_text(text: str) -> str:
    if not text:
        return ""

    text = text.replace("\n", " ")
    text = " ".join(text.split())
    return text.strip()


def split_text(text: str, chunk_size: int = 200, overlap: int = 50) -> list[str]:
    words = clean_text(text).split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])

        if chunk.strip():
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


# =========================================================
# CORE LLM CALL
# =========================================================
def call_groq(
    system_prompt: str,
    user_prompt: str,
    model: str = "llama-3.1-8b-instant",
) -> str:
    client = get_client()

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ],
        temperature=0.3,
    )

    return response.choices[0].message.content


# =========================================================
# GENERAL RESPONSE WRAPPER FOR STREAMLIT UI
# =========================================================
def generate_response(prompt: str, context: str = "") -> str:
    """
    Main wrapper used by streamlit_app.py.
    This function connects the UI with the Groq OpenAI-compatible API.
    """

    system_prompt = """
You are an AI study assistant.

Your job is to help students understand uploaded study materials.
Use the provided context when available.
Be clear, structured, accurate, and concise.
If the answer is not available in the context, say that clearly.
Do not invent information.
"""

    user_prompt = f"""
Context:
{context}

User request:
{prompt}
"""

    try:
        return call_groq(system_prompt, user_prompt)

    except Exception as error:
        return f"LLM connection error: {error}"


# =========================================================
# SUMMARY / STUDY MODES
# =========================================================
def summarize_chunk(client: OpenAI, mode: str, content: str) -> str:
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": MODES[mode],
            },
            {
                "role": "user",
                "content": content,
            },
        ],
        temperature=0.3,
    )

    return response.choices[0].message.content


def handle_other_modes(client: OpenAI, mode: str, text: str) -> str:
    chunks = split_text(text, chunk_size=200, overlap=50)
    partial_outputs = []

    for chunk in chunks:
        output = summarize_chunk(client, mode, chunk)
        partial_outputs.append(output)

    combined_text = " ".join(partial_outputs)

    if len(partial_outputs) == 1:
        return partial_outputs[0]

    final_output = summarize_chunk(client, mode, combined_text)
    return final_output


# =========================================================
# ASK WITH CONTEXT
# =========================================================
def ask_with_context(client: OpenAI, source_text: str, question: str) -> str:
    chunks = split_text(source_text, chunk_size=200, overlap=50)
    partial_answers = []

    for chunk in chunks:
        prompt = f"""
Context:
{chunk}

Question:
{question}

Answer based only on the context. If the answer is not in the context, say so clearly.
"""
        answer = summarize_chunk(client, "ask", prompt)
        partial_answers.append(answer)

    combined_text = " ".join(partial_answers)

    final_prompt = f"""
Context:
{combined_text}

Question:
{question}

Provide one final clear answer based only on the context.
"""
    final_answer = summarize_chunk(client, "ask", final_prompt)
    return final_answer


def answer_with_retrieved_context(
    client: OpenAI,
    retrieved_chunks_with_sources: list[dict],
    question: str,
) -> str:
    context_parts = []

    for item in retrieved_chunks_with_sources:
        source = item.get("source", "Unknown source")
        chunk_index = item.get("chunk_index", "Unknown chunk")
        text = item.get("text", "")

        context_parts.append(
            f"Source: {source} | Chunk: {chunk_index}\n{text}"
        )

    context = "\n\n".join(context_parts)

    prompt = f"""
Use only the context below to answer the question.

If the answer is not in the context, say clearly:
'The answer is not available in the provided context.'

When possible, mention the source names naturally inside the answer.
Do not invent sources.
Do not use outside knowledge.

Context:
{context}

Question:
{question}

Give a clear, concise answer grounded in the retrieved sources.
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": MODES["ask"],
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0.3,
    )

    return response.choices[0].message.content


# =========================================================
# FLASHCARDS
# =========================================================
def generate_flashcards(client_or_text, text: str | None = None) -> str:
    """
    Flexible function:
    - Works as generate_flashcards(client, text)
    - Also works as generate_flashcards(text)
    """

    if text is None:
        client = get_client()
        source_text = client_or_text
    else:
        client = client_or_text
        source_text = text

    shortened_text = clean_text(source_text)[:6000]

    prompt = f"""
Generate concise flashcards from the content.

Rules:
- Create 5 to 10 flashcards
- Each flashcard must have:
  Front: a short question or concept
  Back: a short clear answer or definition
- Keep them useful for revision
- Do not make them too long
- Use this exact format:

Flashcard 1
Front: ...
Back: ...

Flashcard 2
Front: ...
Back: ...

Content:
{shortened_text}
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": "You are a helpful study assistant.",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0.3,
    )

    return response.choices[0].message.content


# =========================================================
# QUIZ EVALUATION
# =========================================================
def evaluate_quiz_in_streamlit(
    client: OpenAI,
    questions_text: str,
    user_answers: str,
) -> str:
    prompt = f"""
You are an expert teacher.

Questions:
{questions_text}

User Answers:
{user_answers}

Evaluate the answers:
- Give a score out of 10
- Show which answers are correct or incorrect
- Provide the correct answers
- Give short feedback for improvement

Important:
- Treat the provided user answers as actual submitted answers.
- Do not say the user did not answer if answers are present.
- For MCQ, compare the selected option with the correct option.
- For short answers, grade based on meaning, not exact wording.

Be clear, structured, and concise.
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": "You are a strict and helpful teacher.",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0.3,
    )

    return response.choices[0].message.content