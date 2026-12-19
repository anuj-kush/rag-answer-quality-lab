
from uuid import uuid4

from app.database import initialize_database
from backend.app.services.embeddings import generate_embeddings
from app.services.vector_store import (
    store_chunks,
    get_document_chunks,
    get_collection_count
)


# Initialize actual ChromaDB
initialize_database()

# Create a unique document ID for testing
document_id = str(uuid4())

chunks = [
    {
        "chunk_number": 1,
        "text": "Python is a programming language.",
        "word_count": 5
    },
    {
        "chunk_number": 2,
        "text": "FastAPI is a Python web framework.",
        "word_count": 6
    }
]

# Generate actual 384-dimensional embeddings
texts = [chunk["text"] for chunk in chunks]

embeddings = generate_embeddings(texts)

# Store chunks in ChromaDB
result = store_chunks(
    document_id,
    "test_document.txt",
    chunks,
    embeddings
)

print("\nStorage result:", result)

# Retrieve stored chunks
retrieved = get_document_chunks(document_id)

print("\nRetrieved documents:")
for document in retrieved["documents"]:
    print("-", document)

print("\nTotal chunks in database:", get_collection_count())

assert len(retrieved["documents"]) == 2

print("\nReal ChromaDB test passed!")
