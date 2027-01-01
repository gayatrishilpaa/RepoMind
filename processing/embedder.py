
import os
import time
import requests

API_URL = "https://api.jina.ai/v1/embeddings"
MODEL = "jina-code-embeddings-0.5b"


def embed_texts(texts, batch_size=32):
    api_key = os.getenv("JINA_API_KEY")

    if not api_key:
        raise ValueError("JINA_API_KEY is not set.")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    all_embeddings = []

    for start in range(0, len(texts), batch_size):
        batch = texts[start:start + batch_size]

        payload = {
            "model": MODEL,
            "task": "nl2code.passage",
            "input": batch
        }

        response = requests.post(
            API_URL,
            headers=headers,
            json=payload,
            timeout=120
        )

        if response.status_code == 429:
            print("Rate limit reached. Waiting 10 seconds...")
            time.sleep(10)
            response = requests.post(
                API_URL,
                headers=headers,
                json=payload,
                timeout=120
            )

        response.raise_for_status()

        result = response.json()
        data = sorted(result["data"], key=lambda item: item["index"])

        batch_embeddings = [
            item["embedding"] for item in data
        ]

        all_embeddings.extend(batch_embeddings)

        print(f"Embedded {len(all_embeddings)} / {len(texts)} chunks")

    return all_embeddings

def embed_query(query):
    api_key = os.getenv("JINA_API_KEY")

    if not api_key:
        raise ValueError("JINA_API_KEY is not set.")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MODEL,
        "task": "nl2code.query",
        "input": [query]
    }

    response = requests.post(
        API_URL,
        headers=headers,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    data = response.json()["data"]

    return data[0]["embedding"]
