
import json
import sys
from pathlib import Path

import chromadb
import pandas as pd

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.services.chunking import split_text_into_chunks
from app.services.embeddings import embedding_service

EVALUATION_DIR = Path(__file__).parent
DOCUMENTS_DIR = EVALUATION_DIR / "sample_documents"
DATASET_PATH = EVALUATION_DIR / "test_questions.json"
RESULTS_DIR = EVALUATION_DIR / "results"

CHUNK_SETTINGS = [
    {"size": 20, "overlap": 5},
    {"size": 30, "overlap": 5},
    {"size": 50, "overlap": 10}
]

TOP_K = 5


def evaluate_chunk_size(client, questions, chunk_size, overlap):
    collection = client.create_collection(
        name=f"chunk_size_{chunk_size}",
        metadata={"hnsw:space": "cosine"}
    )

    all_chunks = []
    all_embeddings = []
    all_metadatas = []
    all_ids = []

    for document_path in sorted(DOCUMENTS_DIR.glob("*.txt")):
        text = document_path.read_text(encoding="utf-8")

        chunks = split_text_into_chunks(
            text,
            chunk_size=chunk_size,
            chunk_overlap=overlap
        )

        for index, chunk in enumerate(chunks):
            all_chunks.append(chunk["text"])
            all_metadatas.append({
                "source": document_path.name,
                "chunk_id": index
            })
            all_ids.append(f"{document_path.stem}_{index}")

    all_embeddings = embedding_service.generate_embeddings(all_chunks)

    collection.add(
        ids=all_ids,
        documents=all_chunks,
        embeddings=all_embeddings,
        metadatas=all_metadatas
    )

    hits = 0
    answerable_count = 0
    details = []

    for item in questions:
        if not item["answerable"]:
            continue

        question = item["question"]
        expected_sources = item["expected_sources"]

        query_embedding = embedding_service.generate_embedding(question)

        result = collection.query(
            query_embeddings=[query_embedding],
            n_results=min(TOP_K, collection.count()),
            include=["metadatas", "documents"]
        )

        retrieved_sources = [
            metadata["source"]
            for metadata in result["metadatas"][0]
        ]

        hit = any(
            source in retrieved_sources
            for source in expected_sources
        )

        answerable_count += 1

        if hit:
            hits += 1

        details.append({
            "chunk_size": chunk_size,
            "question": question,
            "expected_sources": ", ".join(expected_sources),
            "retrieved_sources": ", ".join(retrieved_sources),
            "hit": hit
        })

    hit_rate = hits / answerable_count if answerable_count else 0

    summary = {
        "chunk_size": chunk_size,
        "overlap": overlap,
        "total_chunks": len(all_chunks),
        "average_chunks_per_document": len(all_chunks) / 20,
        "successful_hits": hits,
        "answerable_questions": answerable_count,
        "hit_rate": hit_rate
    }

    return summary, details


def run_comparison():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        questions = json.load(file)

    client = chromadb.EphemeralClient()

    summaries = []
    all_details = []

    for setting in CHUNK_SETTINGS:
        size = setting["size"]
        overlap = setting["overlap"]

        print(f"\n===== CHUNK SIZE: {size} WORDS =====")

        summary, details = evaluate_chunk_size(
            client,
            questions,
            size,
            overlap
        )

        summaries.append(summary)
        all_details.extend(details)

        print(f"Total chunks: {summary['total_chunks']}")
        print(f"Successful hits: {summary['successful_hits']}")
        print(f"Hit Rate@{TOP_K}: {summary['hit_rate']:.2%}")

    summary_df = pd.DataFrame(summaries)
    details_df = pd.DataFrame(all_details)

    summary_df.to_csv(
        RESULTS_DIR / "chunk_size_comparison.csv",
        index=False
    )

    details_df.to_csv(
        RESULTS_DIR / "chunk_size_detailed_results.csv",
        index=False
    )

    print("\n===== CHUNK SIZE COMPARISON =====")
    print(
        summary_df.to_string(
            index=False,
            formatters={"hit_rate": "{:.2%}".format}
        )
    )

    print("\nResults saved in:", RESULTS_DIR)


if __name__ == "__main__":
    run_comparison()
