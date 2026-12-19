
from app.services.retrieval import retrieve_documents
from app.services.llm_service import llm_service


def generate_rag_answer(question, top_k=5):
    # Step 1: Retrieve relevant document chunks
    retrieval_result = retrieve_documents(
        question=question,
        top_k=top_k
    )

    results = retrieval_result.get("results", [])

    # Step 2: Handle empty retrieval
    if not results:
        return {
            "question": question,
            "answer": "I could not find the answer in the provided documents.",
            "sources": [],
            "total_results": 0
        }

    # Step 3: Prepare context
    context_parts = []

    for item in results:
        context_parts.append(
            f"Source: {item.get('source')}\n"
            f"Content: {item.get('text')}"
        )

    context = "\n\n".join(context_parts)

    # Step 4: Generate answer using Gemini
    answer = llm_service.generate_answer(
        question=question,
        context=context
    )

    # Step 5: Return answer and source information
    sources = [
        {
            "source": item.get("source"),
            "document_id": item.get("document_id"),
            "chunk_id": item.get("chunk_id"),
            "similarity": item.get("similarity")
        }
        for item in results
    ]

    return {
        "question": question,
        "answer": answer,
        "sources": sources,
        "total_results": len(results)
    }
