from ingestion.file_filter import get_supported_files

repo_path = "storage/repository"

files = get_supported_files(repo_path)

print("Total supported files:", len(files))

for file in files[:20]:
    print(file)