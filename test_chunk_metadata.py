from ingestion.file_filter import get_supported_files
from processing.chunker import chunk_file

files = get_supported_files("storage/repository")

chunks = chunk_file(files[0])

for chunk in chunks[:3]:
    print("File:", chunk["file_path"])
    print("Start:", chunk["start"])
    print("End:", chunk["end"])
    print("Text length:", len(chunk["text"]))
    print("-" * 40)