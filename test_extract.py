from ingestion.github_loader import extract_repository

zip_path = "storage/repository.zip"
extract_to = "storage/repository"

extract_repository(zip_path, extract_to)