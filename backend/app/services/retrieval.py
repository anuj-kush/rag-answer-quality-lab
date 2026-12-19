
from app.services.embeddings import embedding_service
from app.services.vector_store import vector_store


def retrieve_documents(question: str, top_k: int = 5):

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if top_k < 1 or top_k > 20:
        raise ValueError("top_k must be between 1 and 20.")

    # Generate question embedding
    query_embedding = embedding_service.generate_embedding(
        question
    )

    # Check whether documents are available
    total_chunks = vector_store.count()

    if total_chunks == 0:
        return {
            "question": question,
            "total_results": 0,
            "results": []
        }

    # Search relevant chunks
    results = vector_store.search(
        query_embedding=query_embedding,
        top_k=min(top_k, total_chunks)
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    retrieved_chunks = []

    for text, metadata, distance in zip(
        documents,
        metadatas,
        distances
    ):

        similarity = max(
            0.0,
            min(1.0, 1.0 - float(distance))
        )

        retrieved_chunks.append({
    "text": text,
    "source": metadata.get("source") or metadata.get("filename"),
    "document_id": metadata.get("document_id"),
    "chunk_id": metadata.get("chunk_id") or metadata.get("chunk_number"),
    "distance": float(distance),
    "similarity": similarity
})

    return {
        "question": question,
        "total_results": len(retrieved_chunks),
        "results": retrieved_chunks
    }
