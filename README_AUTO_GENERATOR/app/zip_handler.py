
from pathlib import Path
import zipfile


def extract_zip(zip_path, extract_to):

    zip_path = Path(zip_path)
    extract_to = Path(extract_to)

    if not zip_path.exists():
        raise FileNotFoundError("ZIP file does not exist")

    if not zipfile.is_zipfile(zip_path):
        raise ValueError("Invalid ZIP file")

    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(extract_to)

    return extract_to
