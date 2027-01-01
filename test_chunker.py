from ingestion.file_filter import get_supported_files
from processing.chunker import chunk_file

files = get_supported_files("storage/repository")

total_chunks = 0

for file_path in files:

    chunks = chunk_file(file_path)

    total_chunks += len(chunks)

    print(f"{file_path}: {len(chunks)} chunks")

print("\nTotal files:", len(files))
print("Total chunks:", total_chunks)