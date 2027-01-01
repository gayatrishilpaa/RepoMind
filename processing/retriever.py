import chromadb
from processing.embedder import embed_query


def retrieve_chunks(query, n_results=5):

    client = chromadb.PersistentClient(
        path="storage/chroma_db"
    )

    collection = client.get_collection(
        name="repomind"
    )

    query_embedding = embed_query(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results
    )

    return results