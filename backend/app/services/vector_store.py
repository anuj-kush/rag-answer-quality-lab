
from app.database import collection


class VectorStore:

    def __init__(self, collection_instance=None):
        self.collection = collection_instance or collection

    def add_documents(
        self,
        document_id,
        filename,
        chunks,
        embeddings
    ):

        if not chunks:
            return 0

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Chunks and embeddings count must match."
            )

        ids = [
            f"{document_id}_{index}"
            for index in range(len(chunks))
        ]

        metadatas = [
            {
                "document_id": document_id,
                "source": filename,
                "chunk_id": index
            }
            for index in range(len(chunks))
        ]

        self.collection.add(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas
        )

        return len(chunks)

    def search(self, query_embedding, top_k=5):

        if top_k <= 0:
            raise ValueError("top_k must be positive.")

        return self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

    def delete_document(self, document_id):

        self.collection.delete(
            where={"document_id": document_id}
        )

    def count(self):

        return self.collection.count()

    def list_documents(self):
        records = self.collection.get(include=["metadatas"])

        documents = {}

        metadatas = records.get("metadatas") or []

        for metadata in metadatas:
            if not metadata:
                continue

            document_id = metadata.get("document_id")
            filename = metadata.get("source") or metadata.get("filename")

            if not document_id:
                continue

            if document_id not in documents:
                documents[document_id] = {
                    "document_id": document_id,
                    "filename": filename or "Unknown document",
                    "chunks": 0
                }

            documents[document_id]["chunks"] += 1

        return list(documents.values())


# Create shared vector store instance
vector_store = VectorStore()
