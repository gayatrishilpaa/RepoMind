from processing.retriever import retrieve_chunks

query = "How are HTTP sessions created and managed?"

results = retrieve_chunks(query, n_results=5)

for i in range(len(results["ids"][0])):
    print("\nResult:", i + 1)
    print("File:", results["metadatas"][0][i]["file_path"])
    print("Distance:", results["distances"][0][i])
    print("Text:", results["documents"][0][i][:300])