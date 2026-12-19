
import os
from pathlib import Path

from dotenv import load_dotenv


# Locate the backend directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from backend/.env
load_dotenv(BASE_DIR / ".env")


# Gemini configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


# Embedding configuration
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2"
)


# ChromaDB configuration
_chroma_path = Path(
    os.getenv("CHROMA_DB_PATH", "chroma_db")
)

if not _chroma_path.is_absolute():
    CHROMA_DB_PATH = BASE_DIR / _chroma_path
else:
    CHROMA_DB_PATH = _chroma_path


# RAG configuration
TOP_K = int(os.getenv("TOP_K", "5"))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))

# Upload configuration
MAX_UPLOAD_SIZE_MB = int(
    os.getenv("MAX_UPLOAD_SIZE_MB", "10")
)


def validate_settings():
    """Validate basic project configuration."""

    if TOP_K <= 0:
        raise ValueError("TOP_K must be greater than zero.")

    if CHUNK_SIZE <= 0:
        raise ValueError("CHUNK_SIZE must be greater than zero.")

    if CHUNK_OVERLAP < 0 or CHUNK_OVERLAP >= CHUNK_SIZE:
        raise ValueError(
            "CHUNK_OVERLAP must be non-negative and smaller than CHUNK_SIZE."
        )

    if MAX_UPLOAD_SIZE_MB <= 0:
        raise ValueError("MAX_UPLOAD_SIZE_MB must be greater than zero.")
