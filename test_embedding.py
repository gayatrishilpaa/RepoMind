
import os
import requests

url = "https://api.jina.ai/v1/embeddings"

headers = {
    "Authorization": f"Bearer {os.getenv('JINA_API_KEY')}",
    "Content-Type": "application/json"
}

payload = {
    "model": "jina-code-embeddings-0.5b",
    "task": "nl2code.passage",
    "input": [
        "This function downloads a GitHub repository."
    ]
}

response = requests.post(url, headers=headers, json=payload)

print("Status:", response.status_code)

if response.status_code == 200:
    result = response.json()
    embedding = result["data"][0]["embedding"]

    print("Model:", result["model"])
    print("Embedding dimensions:", len(embedding))
    print("First 5 values:", embedding[:5])
else:
    print(response.text)
