from processing.chunker import chunk_file

file_path = "storage/repository/requests-main/README.md"

chunks = chunk_file(file_path)

if len(chunks) >= 2:

    first_chunk = chunks[0]["text"]
    second_chunk = chunks[1]["text"]

    print("First chunk ends with:")
    print(first_chunk[-200:])

    print("\nSecond chunk starts with:")
    print(second_chunk[:200])

    print("\nOverlap matches:",
          first_chunk[-200:] == second_chunk[:200])

else:
    print("Not enough chunks to test overlap.")