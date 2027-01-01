
from processing.embedder import embed_texts

sample_texts = [
    "def add(a, b): return a + b",
    "This function downloads a repository from GitHub.",
    "class RepositoryLoader: pass"
]

embeddings = embed_texts(sample_texts)

print("\nTotal embeddings:", len(embeddings))
print("Dimensions:", len(embeddings[0]))
print("First 5 values:", embeddings[0][:5])
