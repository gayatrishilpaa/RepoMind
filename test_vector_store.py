from ingestion.file_filter import get_supported_files
from processing.chunker import chunk_file
from processing.embedder import embed_texts
from processing.vector_store import store_embeddings

repo_path = "storage/repository/requests-main"

files = get_supported_files(repo_path)

all_chunks = []

for file_path in files:
    chunks = chunk_file(file_path)
    all_chunks.extend(chunks)

print("Total chunks:", len(all_chunks))

texts = [chunk["text"] for chunk in all_chunks]

embeddings = embed_texts(texts, batch_size=32)

print("Total embeddings:", len(embeddings))

collection = store_embeddings(all_chunks, embeddings)

print("Database count:", collection.count())