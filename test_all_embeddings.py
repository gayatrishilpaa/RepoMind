
from ingestion.file_filter import get_supported_files
from processing.chunker import chunk_file
from processing.embedder import embed_texts

repo_path = "storage/repository/requests-main"

files = get_supported_files(repo_path)

all_chunks = []

for file_path in files:
    chunks = chunk_file(file_path)
    all_chunks.extend(chunks)

print("Total chunks:", len(all_chunks))

texts = [chunk["text"] for chunk in all_chunks]

embeddings = embed_texts(texts, batch_size=32)

print("\nEmbedding completed!")
print("Total chunks:", len(all_chunks))
print("Total embeddings:", len(embeddings))
print("Dimensions:", len(embeddings[0]))
