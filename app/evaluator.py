def evaluate_answers(client, questions, user_answers):
    prompt = f"""
You are an expert teacher.

Questions:
{questions}

User Answers:
{user_answers}

Evaluate the answers:

- Give a score out of 10
- Explain which answers are correct or wrong
- Provide correct answers
- Give feedback to improve

Be clear and structured.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are a strict and helpful teacher."},
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content