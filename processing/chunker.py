from pathlib import Path


def chunk_file(file_path, chunk_size=1000, overlap=200):

    with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
        content = file.read()

    chunks = []

    start = 0

    while start < len(content):

        end = start + chunk_size

        chunk = content[start:end]

        chunks.append({
            "text": chunk,
            "file_path": str(file_path),
            "start": start,
            "end": min(end, len(content))
        })

        start += chunk_size - overlap

    return chunks