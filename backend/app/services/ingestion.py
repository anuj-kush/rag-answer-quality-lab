
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from pypdf import PdfReader

from app.config import BASE_DIR, MAX_UPLOAD_SIZE_MB
from app.services.chunking import split_text_into_chunks
from app.services.embeddings import embedding_service
from app.services.vector_store import vector_store


DOCUMENTS_DIR = BASE_DIR / "data" / "documents"
ORIGINALS_DIR = DOCUMENTS_DIR / "originals"
EXTRACTED_DIR = DOCUMENTS_DIR / "extracted"

ORIGINALS_DIR.mkdir(parents=True, exist_ok=True)
EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".txt"}


def validate_file(filename: str, file_size: int):
    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError("Only PDF and TXT files are allowed.")

    max_size = MAX_UPLOAD_SIZE_MB * 1024 * 1024

    if file_size == 0:
        raise ValueError("Uploaded file is empty.")

    if file_size > max_size:
        raise ValueError(
            f"File is too large. Maximum size is {MAX_UPLOAD_SIZE_MB} MB."
        )

    return extension


def extract_pdf_text(file_content: bytes):
    reader = PdfReader(BytesIO(file_content))

    if reader.is_encrypted:
        raise ValueError("Encrypted PDFs are not supported.")

    extracted_pages = []

    for page in reader.pages:
        page_text = page.extract_text() or ""

        if page_text.strip():
            extracted_pages.append(page_text)

    full_text = "\n\n".join(extracted_pages).strip()

    if not full_text:
        raise ValueError(
            "No readable text found in PDF. Scanned PDFs requiring OCR "
            "are not supported yet."
        )

    return full_text, len(reader.pages)


def extract_txt_text(file_content: bytes):
    try:
        text = file_content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("TXT file must use UTF-8 encoding.") from exc

    text = text.strip()

    if not text:
        raise ValueError("TXT file contains no readable text.")

    return text, None


def process_document(filename: str, file_content: bytes):
    extension = validate_file(filename, len(file_content))

    document_id = str(uuid4())

    original_path = ORIGINALS_DIR / f"{document_id}{extension}"
    extracted_path = EXTRACTED_DIR / f"{document_id}.txt"

    indexed = False

    try:
        # 1. Extract document text
        if extension == ".pdf":
            extracted_text, page_count = extract_pdf_text(file_content)
        else:
            extracted_text, page_count = extract_txt_text(file_content)

        # 2. Split text into chunks
        chunk_data = split_text_into_chunks(extracted_text)

        if not chunk_data:
            raise ValueError("No text chunks were generated.")

        # Your chunking function returns dictionaries.
        # ChromaDB needs a list of text strings.
        chunks = [item["text"] for item in chunk_data]

        # 3. Generate embeddings
        embeddings = embedding_service.generate_embeddings(chunks)

        # 4. Save original and extracted files
        original_path.write_bytes(file_content)
        extracted_path.write_text(extracted_text, encoding="utf-8")

        # 5. Store chunks and embeddings in ChromaDB
        stored_count = vector_store.add_documents(
            document_id=document_id,
            filename=Path(filename).name,
            chunks=chunks,
            embeddings=embeddings
        )

        indexed = True

        return {
            "document_id": document_id,
            "filename": Path(filename).name,
            "file_type": extension.lstrip("."),
            "page_count": page_count,
            "character_count": len(extracted_text),
            "chunk_count": stored_count,
            "status": "processed_and_indexed"
        }

    except Exception:
        if indexed:
            vector_store.delete_document(document_id)

        original_path.unlink(missing_ok=True)
        extracted_path.unlink(missing_ok=True)

        raise
