import requests
import zipfile
from pathlib import Path


def download_repository(repo_url):

    zip_url = repo_url.rstrip("/") + "/archive/refs/heads/main.zip"

    print("Downloading repository...")

    response = requests.get(zip_url)

    print("Status code:", response.status_code)

    if response.status_code == 200:

        with open("storage/repository.zip", "wb") as file:
            file.write(response.content)

        print("Download successful!")

    else:
        print("Download failed!")
        response.raise_for_status()


def extract_repository(zip_path, extract_to):

    print("Extracting repository...")

    destination = Path(extract_to).resolve()

    with zipfile.ZipFile(zip_path, "r") as archive:

        for member in archive.namelist():

            target = (destination / member).resolve()

            if not target.is_relative_to(destination):
                raise ValueError("Unsafe file path detected!")

        archive.extractall(destination)

    print("Extraction successful!")