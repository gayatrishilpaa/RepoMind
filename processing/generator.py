
import os
from groq import Groq

MODEL = "openai/gpt-oss-120b"


def generate_answer(query, context):

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is not set.")

    client = Groq(api_key=api_key.strip())

    prompt = f"""
You are RepoMind, an AI assistant that explains code repositories.

Answer the user's question using ONLY the provided repository context.

Instructions:
1. Explain the answer clearly and simply.
2. Use the retrieved code as your source of information.
3. Do not invent functions, files, or implementation details.
4. If the context does not contain enough information, say so.
5. Mention relevant source file paths when possible.
6. Keep the answer focused on the question.

Repository context:
{context}

User question:
{query}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        max_completion_tokens=1500
    )

    return response.choices[0].message.content
