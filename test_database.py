import chromadb

client = chromadb.PersistentClient(
    path="storage/chroma_db"
)

collection = client.get_collection(
    name="repomind"
)

print("Total records:", collection.count())

results = collection.get(
    ids=["chunk_0", "chunk_1"],
    include=["documents", "metadatas"]
)

for i in range(len(results["ids"])):
    print("\nID:", results["ids"][i])
    print("File:", results["metadatas"][i]["file_path"])
    print("Text:", results["documents"][i][:200])