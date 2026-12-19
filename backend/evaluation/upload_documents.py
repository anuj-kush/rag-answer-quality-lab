
import requests
from pathlib import Path

DOCUMENTS_DIR = Path(__file__).parent / "sample_documents"
UPLOAD_URL = "http://127.0.0.1:8000/upload"


def upload_documents():
    files = [
    path for path in DOCUMENTS_DIR.glob("*.txt")
    if path.name != "python.txt"
]

    print(f"Found {len(files)} documents.\n")

    successful = 0
    failed = 0

    for file_path in files:
        try:
            with open(file_path, "rb") as file:
                response = requests.post(
                    UPLOAD_URL,
                    files={"file": (file_path.name, file, "text/plain")},
                    timeout=120
                )

            if response.status_code == 200:
                successful += 1
                print(f"[SUCCESS] {file_path.name}")
                print("Response:", response.json())
            else:
                failed += 1
                print(f"[FAILED] {file_path.name}")
                print("Status:", response.status_code)
                print("Response:", response.text)

        except requests.RequestException as error:
            failed += 1
            print(f"[ERROR] {file_path.name}: {error}")

    print("\n===== UPLOAD SUMMARY =====")
    print("Total documents:", len(files))
    print("Successful:", successful)
    print("Failed:", failed)


if __name__ == "__main__":
    upload_documents()
