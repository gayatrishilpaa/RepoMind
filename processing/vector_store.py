import chromadb


def store_embeddings(chunks, embeddings):
    client = chromadb.PersistentClient(
        path="storage/chroma_db"
    )

    collection = client.get_or_create_collection(
        name="repomind",
        metadata={"hnsw:space": "cosine"}
    )

    ids = [f"chunk_{i}" for i in range(len(chunks))]

    documents = [chunk["text"] for chunk in chunks]

    metadatas = [
        {
            "file_path": chunk["file_path"],
            "start": chunk["start"],
            "end": chunk["end"]
        }
        for chunk in chunks
    ]

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas
    )

    print(f"Stored {collection.count()} chunks in ChromaDB.")

    return collection