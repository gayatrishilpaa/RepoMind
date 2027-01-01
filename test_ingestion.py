from ingestion.github_loader import download_repository, extract_repository
from ingestion.file_filter import get_supported_files

repo_url = "https://github.com/psf/requests"

# Step 1: Download
download_repository(repo_url)

# Step 2: Extract
extract_repository(
    "storage/repository.zip",
    "storage/repository"
)

# Step 3: Filter
files = get_supported_files("storage/repository")

print("\nIngestion complete!")
print("Total supported files:", len(files))