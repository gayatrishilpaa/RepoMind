from processing.retriever import retrieve_chunks
from processing.generator import generate_answer

query = "How are HTTP sessions created and managed?"

results = retrieve_chunks(query, n_results=5)

context = ""

for i in range(len(results["documents"][0])):
    context += f"""
Source: {results["metadatas"][0][i]["file_path"]}

Code:
{results["documents"][0][i]}

"""

answer = generate_answer(query, context)

print("\nRepoMind Answer:\n")
print(answer)