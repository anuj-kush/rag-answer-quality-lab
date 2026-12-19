
import chromadb

from app.config import CHROMA_DB_PATH


# Create persistent ChromaDB client
client = chromadb.PersistentClient(
    path=str(CHROMA_DB_PATH)
)


# Create or connect to the document collection
collection = client.get_or_create_collection(
    name="rag_documents",
    metadata={"hnsw:space": "cosine"}
)
