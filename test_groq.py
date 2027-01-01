from groq import Groq
import os

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

response = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
        {
            "role": "user",
            "content": "Explain how HTTP sessions work in Python requests in 5 bullet points. Keep the answer under 200 words."
        }
    ],
    max_completion_tokens=1500
)

print(response.choices[0].message.content)